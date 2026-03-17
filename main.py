"""
Main entry point for 8-bit CPU emulator.
Includes dashboard view showing CPU state after each clock cycle.
"""

from cpu import CPU, CPUState
from memory import RAM
from instructions import ISA, OpCode


def load_demo_program(ram: RAM) -> None:
    """
    Load a demo program into RAM:
    
    Address  | OpCode | Operand | Instruction
    ---------|--------|---------|---------------
    0x00     | 0x01   | 0x10    | LOAD A, [0x10]  ; Load 42 into A
    0x02     | 0x02   | 0x11    | ADD A, [0x11]   ; Add 8 to A
    0x04     | 0xFF   | -       | HALT            ; Stop
    
    Data:
    0x10 = 42
    0x11 = 8
    
    Expected: A = (42 + 8) = 50
    """
    program = [
        OpCode.LOAD, 0x10,   # LOAD A, [0x10]
        OpCode.ADD,  0x11,   # ADD A, [0x11]
        OpCode.HALT,         # HALT
    ]
    
    ram.load_program(program)
    
    # Place data at addresses 0x10 and 0x11
    ram.write(0x10, 42)  # First operand
    ram.write(0x11, 8)   # Second operand


def print_dashboard(cpu_state: CPUState, cycle: int, ram: RAM) -> None:
    """Print the dashboard showing CPU state after each cycle."""
    print(f"+-- Cycle {cycle:3d} ----------------------------------------+")
    print(f"| PC: 0x{cpu_state.PC:02x}  | A: 0x{cpu_state.A:02x} ({cpu_state.A:3d}) | B: 0x{cpu_state.B:02x} | C: 0x{cpu_state.C:02x} |")
    print(f"| Status: {'RUNNING' if cpu_state.running else 'HALTED '}                                           |")
    print(f"| RAM[0x10]: {ram.read(0x10):3d} (42)  | RAM[0x11]: {ram.read(0x11):3d} (8)                       |")
    print(f"+-------------------------------------------------------+")


def main():
    """Run the CPU emulator with dashboard."""
    print("=" * 56)
    print("       VIRTUAL 8-BIT CPU EMULATOR")
    print("=" * 56)
    print()
    
    # Initialize components
    ram = RAM(size=256)
    cpu = CPU(ram)
    
    # Load demo program
    load_demo_program(ram)
    
    # Disassemble and show program
    print("Program loaded:")
    for line in ISA.disassemble(ram.data[:8]):
        print(f"   {line}")
    print()
    
    print("Initial memory state:")
    print(f"   RAM[0x10] = {ram.read(0x10)} (expected: 42)")
    print(f"   RAM[0x11] = {ram.read(0x11)} (expected: 8)")
    print()
    
    print("Starting execution...")
    print("=" * 56)
    
    # Run with dashboard
    cycle = 0
    state = cpu.state
    while cpu.running:
        cycle += 1
        state = cpu.step()
        print_dashboard(state, cycle, ram)
    
    print("=" * 56)
    print(f"Execution complete after {cycle} cycles")
    print(f"   Final A register: {state.A} (expected: 50)")


if __name__ == '__main__':
    main()
