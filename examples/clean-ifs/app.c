#include <pthread.h>
#include <sys/neutrino.h>
static pthread_mutex_t lock;
int main(void) {
    pthread_mutexattr_t attr;
    pthread_mutexattr_init(&attr);
    pthread_mutexattr_setprotocol(&attr, PTHREAD_PRIO_INHERIT);
    pthread_mutex_init(&lock, &attr);
    TimerTimeout(CLOCK_REALTIME, _NTO_TIMEOUT_SEND, NULL, NULL, NULL);
    int coid = ConnectAttach(0, 0, 1, 0, 0);
    MsgSend(coid, NULL, 0, NULL, 0);
    return 0;
}
