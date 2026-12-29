#pragma once
int LanConnect(const char *address, int port);
int LanExchange(const void *out, void *in, int size);
void LanClose(void);
int LanStart(void);
int LanActive(void);
int LanId(void);
int LanReady(void);
int LanBlocks(void);
void LanClear(int mask);
int LanBlock(const void *data, int size);
void LanFinish(void);
void LanTick(void);
void LanBarrier(void);
void LanPacket(const void *data);
