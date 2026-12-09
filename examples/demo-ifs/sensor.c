#include <pthread.h>
#include <sys/neutrino.h>
static pthread_mutex_t lock;
const struct sigevent *isr_handler(void *area, int id) {
    printf("tick\n");
    usleep(1000);
    return NULL;
}
int main(void) {
    pthread_mutex_init(&lock, NULL);
    int coid = ConnectAttach(0, 0, 1, 0, 0);
    MsgSend(coid, NULL, 0, NULL, 0);
    while (1) {
        poll_sensor();
    }
    return 0;
}
