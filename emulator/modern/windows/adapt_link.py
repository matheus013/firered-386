"""Adapt only a disposable VBA Link tree for MinGW (TCP link, no POSIX IPC)."""
from pathlib import Path
import sys

src = Path(sys.argv[1]).resolve()
if src == Path(__file__).resolve().parents[2] / 'vba-link/src':
    raise SystemExit('Pass a disposable copy of vba-link/src')


def replace_block(text, start, end, new):
    i = text.index(start)
    return text[:i] + new + text[text.index(end, i):]


p = src / 'sdl/SDL.cpp'
s = p.read_text(encoding='latin1')
# In the legacy speed mode the server reads a previous response. The SDL
# client sends nothing speculatively, so both ends must use synchronous SIO.
s = s.replace('lanlink.speed=1;', 'lanlink.speed=0;')
s = s.replace('ls.Init(NULL);', '''if (lanlink.numgbas < 1 || lanlink.numgbas > 3 ||
                ls.Init(NULL) != 0 || pthread_join(lanlink.thread, NULL) != 0 ||
                !lanlink.connected) {
                fprintf(stderr, "TCP link server failed.\\n");
                return 1;
            }
            lanlink.thread = 0;''')
s = s.replace('lc.Init(gethostbyname(ipserver), NULL);', '''if (!ipserver || lc.Init(gethostbyname(ipserver), NULL) != 0 ||
                pthread_join(lanlink.thread, NULL) != 0 || !lanlink.connected) {
                fprintf(stderr, "TCP link handshake failed.\\n");
                return 1;
            }
            lanlink.thread = 0;''')
s = s.replace('home = getenv("USERPROFILE");', 'char *home = getenv("USERPROFILE");')
s = s.replace('homeDir = getenv("HOME");', '''homeDir = getenv("USERPROFILE");
  if (!homeDir) homeDir = ".";''')
p.write_text(s.replace('mkdir(buf, 0755);', '_mkdir(buf);'), encoding='latin1')


p = src / 'GBALink.h'
s = replace_block(p.read_text(), '#include <errno.h>', '#define LINK_PARENTLOST', '''#include <winsock2.h>
#include <ws2tcpip.h>
#include <pthread.h>
#include <sys/time.h>
#include <errno.h>
#include <unistd.h>

''')
p.write_text(s.replace('int tcpsocket', 'SOCKET tcpsocket'))

p = src / 'LinkTransport.h'
s = p.read_text().replace('#include <poll.h>\n#include <sys/socket.h>', '#include <winsock2.h>')
s = s.replace('int socket,', 'SOCKET socket,').replace('pollfd descriptor', 'WSAPOLLFD descriptor')
s = s.replace('poll(&descriptor', 'WSAPoll(&descriptor').replace('errno == EINTR', 'WSAGetLastError() == WSAEINTR')
s = s.replace('MSG_DONTWAIT | MSG_NOSIGNAL', '0').replace('MSG_DONTWAIT', '0')
s = s.replace('errno != EINTR && errno != EAGAIN && errno != EWOULDBLOCK',
              'WSAGetLastError() != WSAEINTR && WSAGetLastError() != WSAEWOULDBLOCK')
p.write_text(s)

p = src / 'GBALink.cpp'
s = p.read_text().replace('WaitForSingleObject(', 'WaitForLinkEvent(')
# CheckConn receives the first request, it does not send the reply.
s = s.replace('oncesend = true;\n\t}\n\treturn;\n}\n\nvoid lclient::Recv',
              'oncesend = false;\n\t}\n\treturn;\n}\n\nvoid lclient::Recv')
# A two-player client already has both words. Let CheckConn poll for the
# next request instead of blocking emulation waiting for a future packet.
s = s.replace('if(linkid) lc.Recv();\n\t\t\t\t\telse ls.Recv();',
              '''if (linkid && lanlink.numgbas == 1) lc.numtransfers = 0;
                    else if (linkid) lc.Recv();
                    else ls.Recv();''')
s = replace_block(s, 'unsigned long GetLastError()', 'void StartLink', '')
s = s.replace('retcode=pthread_cond_timedwait(&tEvent, &tMut, &timeout);',
              'pthread_mutex_lock(&tMut);\n    retcode=pthread_cond_timedwait(&tEvent, &tMut, &timeout);\n    pthread_mutex_unlock(&tMut);')
s = replace_block(s, 'bool InitLink()', 'linkmem->lastlinktime=0xffffffff;', '''// Windows uses TCP, including localhost. Never attach to Unix shared memory.
static LINKDATA winLocalLink = {};
bool InitLink()
{
    WSADATA wsa;
    if (WSAStartup(MAKEWORD(2, 2), &wsa)) return false;
    lanlink.tcpsocket = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (lanlink.tcpsocket == INVALID_SOCKET) {
        WSACleanup();
        return false;
    }
    int disable = 1;
    setsockopt(lanlink.tcpsocket, IPPROTO_TCP, TCP_NODELAY, (char*)&disable, sizeof(disable));
    linkid = vbaid = 0;
    linkmem = &winLocalLink;
    linkmem->numgbas = 1;
    for (i = 0; i < 4; ++i) {
        if (pthread_cond_init(&linksync[i], NULL) != 0) {
            while (i > 0) pthread_cond_destroy(&linksync[--i]);
            closesocket(lanlink.tcpsocket);
            WSACleanup();
            return false;
        }
    }
    ''')
s = replace_block(s, 'linkmem->numgbas--;\n\tif(!linkid', 'for(i=0;i<4;i++){', 'linkmem->numgbas = 0;\n    ')
s = s.replace('close(lanlink.tcpsocket);\nreturn;', 'close(lanlink.tcpsocket);\n    WSACleanup();\nreturn;')
for handle in ('lanlink.tcpsocket', 'ls.tcpsocket[i]', 'ls.tcpsocket[j]', 'tcpsocket[i]'):
    s = s.replace('close(' + handle + ');', 'closesocket(' + handle + ');')
s = s.replace('closeclosesocket(', 'closesocket(')
s = s.replace('return errno;', 'return WSAGetLastError();')
s = s.replace('fcntl(lanlink.tcpsocket, F_GETFL, &notblock)', 'ioctlsocket(lanlink.tcpsocket, FIONBIO, &notblock)')
s = s.replace('fcntl(lanlink.tcpsocket, F_GETFL, &block);', '')
s = s.replace('if(errno!=EWOULDBLOCK)', 'if(WSAGetLastError()!=WSAEWOULDBLOCK)')
# Winsock reports connection refusal on exceptfds. Never retry connect on
# the same socket or hold startup forever when a server is unreachable.
start = s.index('if(connect(lanlink.tcpsocket,')
s = s[:start] + replace_block(s[start:], 'if(connect(', 'if (!link_transport::receive_exact(',
    '''if (connect(lanlink.tcpsocket, (sockaddr *)&lc.serverinfo, sizeof(sockaddr_in)) == SOCKET_ERROR) {
        if (WSAGetLastError() != WSAEWOULDBLOCK) return NULL;
        FD_ZERO(&fdset);
        FD_SET(lanlink.tcpsocket, &fdset);
        fd_set failed = fdset;
        wsocktimeout.tv_sec = 10;
        wsocktimeout.tv_usec = 0;
        if (select(0, NULL, &fdset, &failed, &wsocktimeout) <= 0 ||
            FD_ISSET(lanlink.tcpsocket, &failed)) return NULL;
    }
    ''')
s = s.replace('MSG_DONTWAIT | MSG_PEEK', 'MSG_PEEK')
s = s.replace('errno != EAGAIN && errno != EWOULDBLOCK && errno != EINTR',
              'WSAGetLastError() != WSAEWOULDBLOCK && WSAGetLastError() != WSAEINTR')
s = s.replace('setsockopt(ls.tcpsocket[i+1],', '''u_long nonblocking = 1;
                if (ioctlsocket(ls.tcpsocket[i+1], FIONBIO, &nonblocking)) {
                    closesocket(ls.tcpsocket[i+1]);
                    return NULL;
                }
                setsockopt(ls.tcpsocket[i+1],''')
s = s.replace('serverinfo.sin_family = AF_INET;', 'if (!hostentry) return WSAHOST_NOT_FOUND;\n    serverinfo.sin_family = AF_INET;')
s = s.replace('printf("Server is ready! Server IP address is: %s\\n", inet_ntoa(*(in_addr*)(gethostbyname(str)->h_addr_list[0])));',
              'printf("Server is ready on TCP port 6478.\\n");')
p.write_text(s)
