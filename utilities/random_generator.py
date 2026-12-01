"""
random_generator.py - Random Username Suffix Generator
=======================================================

This utility solves a critical problem with ParaBank:
ParaBank permanently stores registered users. If you run the automation
a second time with the same username, it fails with:
    "This username already exists."

To prevent this, we generate a unique username based on the original.
However, ParaBank's backend database may truncate usernames that are too long
(e.g., to 15 or 20 characters), which can lead to duplicate errors on subsequent
runs if long timestamps are used.

SOLUTION:
---------
We take a short prefix of the original username (up to 6 characters) and append
a random 6-character alphanumeric string.
This guarantees:
1. Total username length is 12 characters or less (well under database limits).
2. It is highly unique (over 2 billion possible combinations per prefix).
3. It preserves a visual trace of the original username for debugging.

EXAMPLES:
---------
- "mubashra123" -> "mubashx8f2d1"
- "11"          -> "11k9j2p3"
- "!"           -> "!y7t5r1"
"""

import string  # For string constants (lowercase letters and digits)
import random  # For generating random choices


class RandomGenerator:
    """
    RandomGenerator provides methods to generate unique values
    for test data that needs to be different on every test run.
    """

    @staticmethod
    def generate_unique_username(base_username):
        """
        Create a unique, short username by appending a random alphanumeric string
        to a truncated version of the base username.

        Args:
            base_username (str): The original username from the JSON file.

        Returns:
            str: A unique username under 12 characters.
        """
        # Step 1: Get a prefix of the original username (max 6 characters).
        prefix = base_username[:6]

        # Step 2: Define the character pool (lowercase letters + digits).
        char_pool = string.ascii_lowercase + string.digits

        # Step 3: Generate a random 6-character suffix.
        # random.choices selects k characters from the pool with replacement.
        # "".join() merges the list of characters into a single string.
        suffix = "".join(random.choices(char_pool, k=6))

        # Step 4: Combine the prefix and suffix.
        unique_username = f"{prefix}{suffix}"

        return unique_username
