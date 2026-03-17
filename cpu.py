"""
Core CPU module for 8-bit virtual processor.
Implements registers, fetch-decode-execute cycle, and instruction execution.
"""

from dataclasses import dataclass, field
from typing import Optional
from memory import RAM
from instructions import OpCode, ISA


@dataclass
class CPUState:
    """Snapshot of CPU registers for debugging/dashboard."""
    A: int = 0      # Accumulator
    B: int = 0      # General purpose register
    C: int = 0      # General purpose register
    PC: int = 0     # Program Counter (points to next instruction)
    running: bool = True
    
    def __str__(self) -> str:
        return f"PC:0x{self.PC:02x} | A:0x{self.A:02x} | B:0x{self.B:02x} | C:0x{self.C:02x} | {'RUN' if self.running else 'HALT'}"


class CPU:
    """
    8-bit CPU emulator with fetch-decode-execute cycle.
    
    Architecture:
    - 8-bit data bus (values 0-255)
    - 256-byte address space
    - Registers: A (accumulator), B, C (GP), PC (program counter)
    """
    
    def __init__(self, memory: RAM):
        self.ram = memory
        self.reset()
    
    def reset(self) -> None:
        """Reset all registers to initial state."""
        self.A = 0
        self.B = 0
        self.C = 0
        self.PC = 0
        self.running = True
    
    @property
    def state(self) -> CPUState:
        """Get current CPU state snapshot."""
        return CPUState(A=self.A, B=self.B, C=self.C, PC=self.PC, running=self.running)
    
    def fetch(self) -> int:
        """Fetch: Read instruction byte from memory at PC."""
        opcode = self.ram.read(self.PC)
        self.PC = (self.PC + 1) % 256  # 8-bit wrap for program counter
        return opcode
    
    def fetch_operand(self) -> int:
        """Fetch: Read operand byte from memory at PC."""
        operand = self.ram.read(self.PC)
        self.PC = (self.PC + 1) % 256
        return operand
    
    def execute(self, opcode: int) -> None:
        """
        Execute: Perform the instruction.
        
        Bit-width logic:
        - All arithmetic uses % 256 to enforce 8-bit overflow
        - This simulates wrapping in hardware (like real 8-bit CPUs)
        """
        opcode_enum = OpCode(opcode)
        
        if opcode_enum == OpCode.LOAD:
            addr = self.fetch_operand()
            value = self.ram.read(addr)
            self.A = value % 256  # 8-bit enforcement
        
        elif opcode_enum == OpCode.ADD:
            addr = self.fetch_operand()
            value = self.ram.read(addr)
            self.A = (self.A + value) % 256  # 8-bit overflow (wrap around)
        
        elif opcode_enum == OpCode.HALT:
            self.running = False
        
        else:
            # Unknown opcode - treat as NOP, advance PC
            pass
    
    def step(self) -> CPUState:
        """
        Execute one完整的 fetch-decode-execute cycle.
        Returns the CPU state after the cycle.
        """
        if not self.running:
            return self.state
        
        opcode = self.fetch()
        self.execute(opcode)
        
        return self.state
    
    def run(self, max_cycles: int = 1000) -> CPUState:
        """
        Run the CPU continuously until HALT or max cycles reached.
        Returns final CPU state.
        """
        for _ in range(max_cycles):
            if not self.running:
                break
            self.step()
        
        return self.state
