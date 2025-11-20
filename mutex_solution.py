"""
Dining Philosophers Problem - Mutex/Arbitrator Solution

This solution uses a central arbitrator (waiter) that ensures at most N-1 philosophers
can attempt to pick up forks at the same time, preventing deadlock.
"""

import threading
import time
import random


class Fork:
    """Represents a fork that can be picked up by philosophers."""
    
    def __init__(self, fork_id):
        """
        Initialize a fork with a unique ID.
        
        Args:
            fork_id: Unique identifier for the fork
        """
        self.fork_id = fork_id
        self.lock = threading.Lock()
    
    def pick_up(self):
        """Acquire the fork (blocking operation)."""
        self.lock.acquire()
    
    def put_down(self):
        """Release the fork."""
        self.lock.release()


class Philosopher(threading.Thread):
    """Represents a philosopher that thinks and eats."""
    
    def __init__(self, philosopher_id, left_fork, right_fork, waiter, num_meals=5):
        """
        Initialize a philosopher.
        
        Args:
            philosopher_id: Unique identifier for the philosopher
            left_fork: Fork to the philosopher's left
            right_fork: Fork to the philosopher's right
            waiter: Semaphore acting as the waiter/arbitrator
            num_meals: Number of times the philosopher should eat
        """
        super().__init__()
        self.philosopher_id = philosopher_id
        self.left_fork = left_fork
        self.right_fork = right_fork
        self.waiter = waiter
        self.num_meals = num_meals
        self.meals_eaten = 0
    
    def think(self):
        """Philosopher thinks for a random amount of time."""
        print(f"Philosopher {self.philosopher_id} is thinking...")
        time.sleep(random.uniform(0.1, 0.5))
    
    def eat(self):
        """Philosopher eats for a random amount of time."""
        print(f"Philosopher {self.philosopher_id} is eating (meal {self.meals_eaten + 1}/{self.num_meals})")
        time.sleep(random.uniform(0.1, 0.3))
        self.meals_eaten += 1
    
    def run(self):
        """Main philosopher lifecycle: think, get permission, pick up forks, eat, put down forks."""
        while self.meals_eaten < self.num_meals:
            self.think()
            
            # Request permission from waiter (arbitrator)
            print(f"Philosopher {self.philosopher_id} is hungry, requesting permission...")
            self.waiter.acquire()
            
            # Pick up forks
            print(f"Philosopher {self.philosopher_id} got permission, picking up forks...")
            self.left_fork.pick_up()
            print(f"Philosopher {self.philosopher_id} picked up left fork {self.left_fork.fork_id}")
            self.right_fork.pick_up()
            print(f"Philosopher {self.philosopher_id} picked up right fork {self.right_fork.fork_id}")
            
            # Eat
            self.eat()
            
            # Put down forks
            self.left_fork.put_down()
            self.right_fork.put_down()
            print(f"Philosopher {self.philosopher_id} put down both forks")
            
            # Release waiter permission
            self.waiter.release()
        
        print(f"✓ Philosopher {self.philosopher_id} finished all meals!")


def main():
    """
    Main function to set up and run the dining philosophers simulation.
    Uses a semaphore (waiter) to limit concurrent access to N-1 philosophers.
    """
    NUM_PHILOSOPHERS = 5
    NUM_MEALS = 3
    
    print(f"Starting Dining Philosophers - Mutex/Arbitrator Solution")
    print(f"Number of philosophers: {NUM_PHILOSOPHERS}")
    print(f"Meals per philosopher: {NUM_MEALS}")
    print("-" * 60)
    
    # Create forks
    forks = [Fork(i) for i in range(NUM_PHILOSOPHERS)]
    
    # Create waiter semaphore (allows N-1 philosophers to dine concurrently)
    waiter = threading.Semaphore(NUM_PHILOSOPHERS - 1)
    
    # Create philosophers
    philosophers = []
    for i in range(NUM_PHILOSOPHERS):
        left_fork = forks[i]
        right_fork = forks[(i + 1) % NUM_PHILOSOPHERS]
        philosopher = Philosopher(i, left_fork, right_fork, waiter, NUM_MEALS)
        philosophers.append(philosopher)
    
    # Start all philosophers
    start_time = time.time()
    for philosopher in philosophers:
        philosopher.start()
    
    # Wait for all philosophers to finish
    for philosopher in philosophers:
        philosopher.join()
    
    end_time = time.time()
    
    print("-" * 60)
    print(f"All philosophers finished!")
    print(f"Total time: {end_time - start_time:.2f} seconds")


if __name__ == "__main__":
    main()

