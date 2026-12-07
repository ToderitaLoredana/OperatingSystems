/* fire.c - Lab 17 Part 2: four threads race on one shared counter. */
#include <pthread.h>
#include <stdio.h>

#define N 1000000
#define THREADS 4

long counter = 0;

static void *work(void *arg)
{
  long id = (long)arg;
  printf("thread %ld sees counter = %ld\n", id, counter);
  for (int i = 0; i < N; i++)
    counter++;
  return NULL;
}

int main(void)
{
  pthread_t threads[THREADS];

  for (long i = 0; i < THREADS; i++)
    pthread_create(&threads[i], NULL, work, (void *)(i + 1));
  for (int i = 0; i < THREADS; i++)
    pthread_join(threads[i], NULL);

  printf("expected: %d\n", THREADS * N);
  printf("counter: %ld    (lost updates: the race)\n", counter);
  return 0;
}
