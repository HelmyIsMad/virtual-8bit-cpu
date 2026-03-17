"""
Memory module for 8-bit CPU emulator.
Implements 256-byte RAM with byte-level addressing.
"""


class RAM:
    """256-byte RAM for the 8-bit CPU."""
    
    def __init__(self, size: int = 256):
        self.size = size
        self.data = [0] * size  # All bytes initialized to 0
    
    def read(self, address: int) -> int:
        """Read a byte from the specified address."""
        # Address masking ensures we stay within 0-255 bounds
        address = address % 256
        return self.data[address]
    
    def write(self, address: int, value: int) -> None:
        """Write a byte to the specified address."""
        # Bit-width enforcement: wrap to 8 bits (0-255)
        address = address % 256
        value = value % 256
        self.data[address] = value
    
    def load_program(self, program: list[int]) -> None:
        """Load a program into memory starting at address 0."""
        for i, byte in enumerate(program):
            if i < self.size:
                self.data[i] = byte % 256
    
    def dump(self, start: int = 0, length: int = 16) -> str:
        """Return a hex dump of memory for debugging."""
        lines = []
        for i in range(start, min(start + length, self.size), 16):
            hex_vals = ' '.join(f'{self.data[i + j]:02x}' for j in range(min(16, self.size - i)))
            ascii_vals = ''.join(chr(self.data[i + j]) if 32 <= self.data[i + j] < 127 else '.' for j in range(min(16, self.size - i)))
            lines.append(f'{i:04x}: {hex_vals}  {ascii_vals}')
        return '\n'.join(lines)
