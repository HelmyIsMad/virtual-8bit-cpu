"""
Instruction Set Architecture (ISA) for 8-bit CPU.
Defines opcodes, instruction formats, and execution logic.
"""

from typing import Callable
from enum import IntEnum


class OpCode(IntEnum):
    """CPU opcodes - each is a single byte."""
    LOAD = 0x01   # LOAD A, [address]
    ADD  = 0x02   # ADD A, [address] 
    HALT = 0xFF   # Stop execution


class Instruction:
    """Represents a single CPU instruction."""
    
    def __init__(self, opcode: int, operands: list[int] | None = None):
        self.opcode = opcode
        self.operands = operands if operands is not None else []
    
    @property
    def length(self) -> int:
        """Instruction length in bytes (opcode + operands)."""
        return 1 + len(self.operands)


class ISA:
    """Instruction Set Architecture definition."""
    
    # Instruction format: opcode -> (name, operand_count, description)
    INSTRUCTION_TABLE = {
        OpCode.LOAD: ('LOAD', 1, 'A = RAM[addr]'),
        OpCode.ADD:  ('ADD',  1, 'A = (A + RAM[addr]) % 256'),
        OpCode.HALT: ('HALT', 0, 'Stop execution'),
    }
    
    @classmethod
    def decode(cls, opcode_byte: int) -> Instruction | None:
        """Decode a raw opcode byte into an Instruction."""
        opcode = opcode_byte % 256  # Enforce 8-bit width
        
        try:
            opcode_enum = OpCode(opcode)
        except ValueError:
            return None
        
        if opcode_enum not in cls.INSTRUCTION_TABLE:
            return None
        
        name, operand_count, desc = cls.INSTRUCTION_TABLE[opcode_enum]
        return Instruction(opcode, [0] * operand_count)
    
    @classmethod
    def get_name(cls, opcode: int) -> str:
        """Get human-readable name for opcode."""
        try:
            opcode_enum = OpCode(opcode)
            if opcode_enum in cls.INSTRUCTION_TABLE:
                return cls.INSTRUCTION_TABLE[opcode_enum][0]
        except ValueError:
            pass
        return f'UNK(0x{opcode:02x})'
    
    @classmethod
    def disassemble(cls, program: list[int]) -> list[str]:
        """Disassemble a program into human-readable format."""
        lines = []
        i = 0
        while i < len(program):
            opcode = program[i]
            inst = cls.decode(opcode)
            if inst:
                if inst.operands:
                    operand_str = ', '.join(f'0x{program[i+j+1]:02x}' for j in range(len(inst.operands)))
                    lines.append(f'{i:04x}: {cls.get_name(opcode)} {operand_str}')
                else:
                    lines.append(f'{i:04x}: {cls.get_name(opcode)}')
                i += inst.length
            else:
                lines.append(f'{i:04x}: DATA 0x{opcode:02x}')
                i += 1
        return lines
