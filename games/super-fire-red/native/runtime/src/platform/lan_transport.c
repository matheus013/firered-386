#include <stdlib.h>
// One synchronous peer per game process. Only the game thread calls this API.
#ifdef _WIN32
#ifndef _WIN32_WINNT
#define _WIN32_WINNT 0x0600
#endif
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
typedef SOCKET LanSocket;
typedef int LanLen;
#define INVALID_FD INVALID_SOCKET
#define CloseFd closesocket
static int winsockReady;
static long long NowMs(void) { return (long long)GetTickCount64(); }
static int Interrupted(void) { return WSAGetLastError() == WSAEINTR; }
static int Pending(void)
{
    int err = WSAGetLastError();
    return err == WSAEWOULDBLOCK || err == WSAEINPROGRESS || err == WSAEINTR;
}
static int Nonblocking(LanSocket fd)
{
    u_long enabled = 1;
    return ioctlsocket(fd, FIONBIO, &enabled) == 0;
}
#define SEND_FLAGS 0
#else
#define _POSIX_C_SOURCE 200809L
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netinet/tcp.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>
typedef int LanSocket;
typedef socklen_t LanLen;
#define INVALID_FD (-1)
#define CloseFd close
static long long NowMs(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}
static int Interrupted(void) { return errno == EINTR; }
static int Pending(void)
{
    return errno == EAGAIN || errno == EWOULDBLOCK || errno == EINPROGRESS || errno == EINTR;
}
static int Nonblocking(LanSocket fd)
{
    int flags = fcntl(fd, F_GETFL);
    return fd < FD_SETSIZE && flags >= 0 && fcntl(fd, F_SETFL, flags | O_NONBLOCK) == 0;
}
#define SEND_FLAGS MSG_NOSIGNAL
#endif

static LanSocket peer = INVALID_FD;

void LanClose(void)
{
    if (peer != INVALID_FD)
        CloseFd(peer);
    peer = INVALID_FD;
#ifdef _WIN32
    if (winsockReady)
        WSACleanup();
    winsockReady = 0;
#endif
}

enum { READABLE = 1, WRITABLE = 2 };

// The same deadline applies across partial transfers and interrupted waits.
static int WaitFor(LanSocket fd, int events, long long deadline)
{
    for (;;)
    {
        long long ms = deadline - NowMs();
        struct timeval timeout;
        fd_set reads, writes, errors;
        int result;
        if (ms <= 0)
            return 0;
        timeout.tv_sec = (long)(ms / 1000);
        timeout.tv_usec = (long)(ms % 1000) * 1000;
        FD_ZERO(&reads);
        FD_ZERO(&writes);
        FD_ZERO(&errors);
        FD_SET(fd, &errors);
        if (events & READABLE) FD_SET(fd, &reads);
        if (events & WRITABLE) FD_SET(fd, &writes);
        result = select((int)fd + 1, &reads, &writes, &errors, &timeout);
        if (result < 0 && Interrupted())
            continue;
        if (result <= 0 || FD_ISSET(fd, &errors))
            return 0;
        return (FD_ISSET(fd, &reads) ? READABLE : 0) | (FD_ISSET(fd, &writes) ? WRITABLE : 0);
    }
}

int LanConnect(const char *address, int port)
{
    struct sockaddr_in endpoint = {0};
    int enabled = 1;
    long long deadline = NowMs() + 15000;
    LanClose();
    if (port < 1 || port > 65535)
        return 0;
#ifdef _WIN32
    WSADATA data;
    if (WSAStartup(MAKEWORD(2, 2), &data) != 0)
        return 0;
    winsockReady = 1;
#endif
    endpoint.sin_family = AF_INET;
    endpoint.sin_port = htons((unsigned short)port);
    peer = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
    if (peer == INVALID_FD || !Nonblocking(peer))
        goto fail;
    if (!address)
    {
        LanSocket client;
        struct sockaddr_in actual = {0};
        LanLen actualSize = sizeof(actual);
        struct in_addr expected;
        const char *allowed = getenv("GW_LAN_PEER");
        if (!allowed || !*allowed) allowed = "127.0.0.1";
        if (inet_pton(AF_INET, allowed, &expected) != 1) goto fail;
#ifndef _WIN32
        setsockopt(peer, SOL_SOCKET, SO_REUSEADDR, &enabled, sizeof(enabled));
#endif
        endpoint.sin_addr.s_addr = htonl(INADDR_ANY);
        if (bind(peer, (struct sockaddr *)&endpoint, sizeof(endpoint)) != 0 || listen(peer, 1) != 0)
            goto fail;
        do
        {
            if (!WaitFor(peer, READABLE, deadline))
                goto fail;
            client = accept(peer, (struct sockaddr *)&actual, &actualSize);
        } while (client == INVALID_FD && Pending());
        CloseFd(peer);
        peer = client;
        if (peer == INVALID_FD || actual.sin_addr.s_addr != expected.s_addr || !Nonblocking(peer))
            goto fail;
    }
    else
    {
        if (inet_pton(AF_INET, address, &endpoint.sin_addr) != 1)
            goto fail;
        if (connect(peer, (struct sockaddr *)&endpoint, sizeof(endpoint)) != 0)
        {
            int error = 0;
            LanLen len = sizeof(error);
            if (!Pending() || !WaitFor(peer, WRITABLE, deadline)
                || getsockopt(peer, SOL_SOCKET, SO_ERROR, (char *)&error, &len) != 0 || error)
                goto fail;
        }
    }
    if (setsockopt(peer, IPPROTO_TCP, TCP_NODELAY, (const char *)&enabled, sizeof(enabled)) != 0)
        goto fail;
    return 1;
fail:
    LanClose();
    return 0;
}

// Both peers must supply distinct send/receive buffers of the same fixed size.
int LanExchange(const void *out, void *in, int size)
{
    int sent = 0, received = 0;
    long long deadline = NowMs() + 3000;
    if (peer == INVALID_FD || !out || !in || size <= 0)
        return 0;
    while (sent < size || received < size)
    {
        int events = WaitFor(peer, (sent < size ? WRITABLE : 0) |
                                   (received < size ? READABLE : 0), deadline);
        if (!events)
            goto fail;
        if (events & WRITABLE)
        {
            int n = send(peer, (const char *)out + sent, size - sent, SEND_FLAGS);
            if (n > 0) sent += n;
            else if (n == 0 || !Pending()) goto fail;
        }
        if (events & READABLE)
        {
            int n = recv(peer, (char *)in + received, size - received, 0);
            if (n > 0) received += n;
            else if (n == 0 || !Pending()) goto fail;
        }
    }
    return 1;
fail:
    LanClose();
    return 0;
}
