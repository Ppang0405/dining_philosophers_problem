"""
Dining Philosophers Problem - Actor Model Solution

This solution uses the Actor Model where philosophers and forks are independent actors
that communicate through asynchronous message passing. This eliminates shared state
and provides natural deadlock prevention through message protocols.
"""

import asyncio
import random
from enum import Enum
from dataclasses import dataclass
from typing import Optional


class MessageType(Enum):
    """Types of messages that can be sent between actors."""
    REQUEST_FORKS = "request_forks"
    FORKS_GRANTED = "forks_granted"
    FORKS_DENIED = "forks_denied"
    RELEASE_FORKS = "release_forks"
    REQUEST_FORK = "request_fork"
    FORK_GRANTED = "fork_granted"
    FORK_DENIED = "fork_denied"
    RELEASE_FORK = "release_fork"


@dataclass
class Message:
    """Represents a message passed between actors."""
    msg_type: MessageType
    sender_id: int
    data: Optional[dict] = None


class ForkActor:
    """
    Actor representing a fork.
    Handles requests to acquire and release the fork.
    """
    
    def __init__(self, fork_id):
        """
        Initialize a fork actor.
        
        Args:
            fork_id: Unique identifier for the fork
        """
        self.fork_id = fork_id
        self.available = True
        self.holder_id = None
        self.queue = asyncio.Queue()
    
    async def run(self):
        """Main message processing loop for the fork actor."""
        while True:
            message = await self.queue.get()
            
            if message.msg_type == MessageType.REQUEST_FORK:
                await self._handle_request(message)
            elif message.msg_type == MessageType.RELEASE_FORK:
                await self._handle_release(message)
    
    async def _handle_request(self, message):
        """
        Handle a request to acquire the fork.
        
        Args:
            message: The request message containing philosopher ID
        """
        if self.available:
            self.available = False
            self.holder_id = message.sender_id
            print(f"  Fork {self.fork_id}: Granted to Philosopher {message.sender_id}")
            # Send response back through callback
            if message.data and 'callback' in message.data:
                await message.data['callback'].put(
                    Message(MessageType.FORK_GRANTED, self.fork_id, {'fork_id': self.fork_id})
                )
        else:
            print(f"  Fork {self.fork_id}: Denied to Philosopher {message.sender_id} (held by {self.holder_id})")
            if message.data and 'callback' in message.data:
                await message.data['callback'].put(
                    Message(MessageType.FORK_DENIED, self.fork_id, {'fork_id': self.fork_id})
                )
    
    async def _handle_release(self, message):
        """
        Handle a release of the fork.
        
        Args:
            message: The release message containing philosopher ID
        """
        if self.holder_id == message.sender_id:
            self.available = True
            self.holder_id = None
            print(f"  Fork {self.fork_id}: Released by Philosopher {message.sender_id}")
    
    async def send_message(self, message):
        """
        Send a message to this fork actor.
        
        Args:
            message: The message to send
        """
        await self.queue.put(message)


class PhilosopherActor:
    """
    Actor representing a philosopher.
    Handles the think-eat cycle by sending messages to fork actors.
    """
    
    def __init__(self, philosopher_id, left_fork, right_fork, num_meals=5):
        """
        Initialize a philosopher actor.
        
        Args:
            philosopher_id: Unique identifier for the philosopher
            left_fork: Left fork actor
            right_fork: Right fork actor
            num_meals: Number of times the philosopher should eat
        """
        self.philosopher_id = philosopher_id
        self.left_fork = left_fork
        self.right_fork = right_fork
        self.num_meals = num_meals
        self.meals_eaten = 0
        self.response_queue = asyncio.Queue()
    
    async def think(self):
        """Philosopher thinks for a random amount of time."""
        print(f"Philosopher {self.philosopher_id} is thinking...")
        await asyncio.sleep(random.uniform(0.1, 0.5))
    
    async def eat(self):
        """Philosopher eats for a random amount of time."""
        print(f"Philosopher {self.philosopher_id} is eating (meal {self.meals_eaten + 1}/{self.num_meals})")
        await asyncio.sleep(random.uniform(0.1, 0.3))
        self.meals_eaten += 1
    
    async def request_forks(self):
        """
        Request both forks by sending messages to fork actors.
        Returns True if both forks are acquired, False otherwise.
        
        Returns:
            bool: True if both forks were acquired successfully
        """
        print(f"Philosopher {self.philosopher_id} is hungry, requesting forks...")
        
        # Request left fork
        await self.left_fork.send_message(
            Message(MessageType.REQUEST_FORK, self.philosopher_id, 
                   {'callback': self.response_queue})
        )
        
        # Wait for left fork response
        left_response = await self.response_queue.get()
        
        if left_response.msg_type == MessageType.FORK_GRANTED:
            # Request right fork
            await self.right_fork.send_message(
                Message(MessageType.REQUEST_FORK, self.philosopher_id,
                       {'callback': self.response_queue})
            )
            
            # Wait for right fork response
            right_response = await self.response_queue.get()
            
            if right_response.msg_type == MessageType.FORK_GRANTED:
                return True
            else:
                # Release left fork if right fork denied
                await self.left_fork.send_message(
                    Message(MessageType.RELEASE_FORK, self.philosopher_id)
                )
                return False
        else:
            return False
    
    async def release_forks(self):
        """Release both forks by sending messages to fork actors."""
        await self.left_fork.send_message(
            Message(MessageType.RELEASE_FORK, self.philosopher_id)
        )
        await self.right_fork.send_message(
            Message(MessageType.RELEASE_FORK, self.philosopher_id)
        )
        print(f"Philosopher {self.philosopher_id} released both forks")
    
    async def run(self):
        """Main philosopher lifecycle using actor message passing."""
        while self.meals_eaten < self.num_meals:
            await self.think()
            
            # Try to acquire both forks
            acquired = await self.request_forks()
            
            if acquired:
                # Successfully got both forks
                await self.eat()
                await self.release_forks()
            else:
                # Failed to get forks, wait and retry
                print(f"Philosopher {self.philosopher_id} couldn't get both forks, retrying...")
                await asyncio.sleep(random.uniform(0.05, 0.15))
        
        print(f"✓ Philosopher {self.philosopher_id} finished all meals!")


async def main():
    """
    Main function to set up and run the dining philosophers simulation.
    Uses the Actor Model with asynchronous message passing.
    """
    NUM_PHILOSOPHERS = 5
    NUM_MEALS = 3
    
    print(f"Starting Dining Philosophers - Actor Model Solution")
    print(f"Number of philosophers: {NUM_PHILOSOPHERS}")
    print(f"Meals per philosopher: {NUM_MEALS}")
    print("-" * 60)
    
    # Create fork actors
    forks = [ForkActor(i) for i in range(NUM_PHILOSOPHERS)]
    
    # Start fork actors
    fork_tasks = [asyncio.create_task(fork.run()) for fork in forks]
    
    # Create philosopher actors
    philosophers = []
    for i in range(NUM_PHILOSOPHERS):
        left_fork = forks[i]
        right_fork = forks[(i + 1) % NUM_PHILOSOPHERS]
        philosopher = PhilosopherActor(i, left_fork, right_fork, NUM_MEALS)
        philosophers.append(philosopher)
    
    # Run all philosophers concurrently
    philosopher_tasks = [asyncio.create_task(p.run()) for p in philosophers]
    
    # Wait for all philosophers to finish
    await asyncio.gather(*philosopher_tasks)
    
    # Cancel fork tasks (they run indefinitely)
    for task in fork_tasks:
        task.cancel()
    
    print("-" * 60)
    print(f"All philosophers finished!")


if __name__ == "__main__":
    asyncio.run(main())

