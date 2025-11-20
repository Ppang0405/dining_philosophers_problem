"""
Dining Philosophers Problem - Resource Hierarchy Solution

This solution prevents deadlock by imposing a total ordering on the forks.
Philosophers always pick up the lower-numbered fork first, then the higher-numbered fork.
This breaks the circular wait condition and prevents deadlock.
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
    
    def __init__(self, philosopher_id, left_fork, right_fork, num_meals=5):
        """
        Initialize a philosopher.
        
        Args:
            philosopher_id: Unique identifier for the philosopher
            left_fork: Fork to the philosopher's left
            right_fork: Fork to the philosopher's right
            num_meals: Number of times the philosopher should eat
        """
        super().__init__()
        self.philosopher_id = philosopher_id
        self.left_fork = left_fork
        self.right_fork = right_fork
        self.num_meals = num_meals
        self.meals_eaten = 0
        
        # Determine fork order based on fork IDs (resource hierarchy)
        if left_fork.fork_id < right_fork.fork_id:
            self.first_fork = left_fork
            self.second_fork = right_fork
        else:
            self.first_fork = right_fork
            self.second_fork = left_fork
    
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
        """
        Main philosopher lifecycle: think, pick up forks (in order), eat, put down forks.
        Forks are always picked up in order of their ID (lower first, then higher).
        """
        while self.meals_eaten < self.num_meals:
            self.think()
            
            print(f"Philosopher {self.philosopher_id} is hungry...")
            
            # Pick up first fork (lower ID)
            self.first_fork.pick_up()
            print(f"Philosopher {self.philosopher_id} picked up fork {self.first_fork.fork_id}")
            
            # Pick up second fork (higher ID)
            self.second_fork.pick_up()
            print(f"Philosopher {self.philosopher_id} picked up fork {self.second_fork.fork_id}")
            
            # Eat
            self.eat()
            
            # Put down forks (order doesn't matter for release)
            self.first_fork.put_down()
            self.second_fork.put_down()
            print(f"Philosopher {self.philosopher_id} put down both forks")
        
        print(f"✓ Philosopher {self.philosopher_id} finished all meals!")


def main():
    """
    Main function to set up and run the dining philosophers simulation.
    Uses resource hierarchy to prevent deadlock.
    """
    NUM_PHILOSOPHERS = 5
    NUM_MEALS = 3
    
    print(f"Starting Dining Philosophers - Resource Hierarchy Solution")
    print(f"Number of philosophers: {NUM_PHILOSOPHERS}")
    print(f"Meals per philosopher: {NUM_MEALS}")
    print("-" * 60)
    
    # Create forks with numbered IDs
    forks = [Fork(i) for i in range(NUM_PHILOSOPHERS)]
    
    # Create philosophers
    philosophers = []
    for i in range(NUM_PHILOSOPHERS):
        left_fork = forks[i]
        right_fork = forks[(i + 1) % NUM_PHILOSOPHERS]
        philosopher = Philosopher(i, left_fork, right_fork, NUM_MEALS)
        philosophers.append(philosopher)
        
        # Show which forks each philosopher will use
        first = min(left_fork.fork_id, right_fork.fork_id)
        second = max(left_fork.fork_id, right_fork.fork_id)
        print(f"Philosopher {i} will pick up fork {first} first, then fork {second}")
    
    print("-" * 60)
    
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

