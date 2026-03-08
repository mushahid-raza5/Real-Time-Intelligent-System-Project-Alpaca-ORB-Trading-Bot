"""
Problem Statement

Write a Python program that models the following scenario:

1. Thread 1 adds $1 to a shared balance variable 10,000,000 times.

2. Thread 2 subtracts $1 from the same balance variable 10,000,000 times.

3.Both threads execute concurrently.

"""
import time
import threading

balance = 0
NUMBER_TIMES_BANK = 10_000_000
def transaction(number_of_times, value):
    global balance
    for i in range(number_of_times):
        balance += value
seb=threading.Thread(target=transaction,
                    args=(NUMBER_TIMES_BANK,1))
nic=threading.Thread(target=transaction,
                    args=(NUMBER_TIMES_BANK,-1))
seb.start()
nic.start()
seb.join()
nic.join()

print(balance)
print('end of the code')