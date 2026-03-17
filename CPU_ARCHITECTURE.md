# Virtual 8-bit CPU Emulator - Architecture & Code Flow

## Overview

This emulator implements a synchronous 8-bit CPU with 256-byte RAM, featuring a modular architecture that separates memory, CPU logic, and instruction handling.

---

## File Structure

```
├── main.py          # Entry point, demo program, dashboard
├── cpu.py           # Core CPU logic (registers, fetch-decode-execute)
├── memory.py        # 256-byte RAM implementation
└── instructions.py  # ISA definitions (opcodes, disassembly)
```

---

## Memory Module (`memory.py`)

### RAM Class

**Purpose:** Implements 256-byte random-access memory with byte-level addressing.

#### Key Methods:

| Method | Description |
|--------|-------------|
| `read(address)` | Reads a byte from the specified address (0-255) |
| `write(address, value)` | Writes a byte to memory |
| `load_program(program)` | Loads a list of bytes starting at address 0 |
| `dump(start, length)` | Returns hex dump for debugging |

#### Address & Value Wrapping:

```python
address = address % 256  # Ensures 0-255 range
value = value % 256      # Enforces 8-bit width
```

The `% 256` operations simulate hardware behavior where addresses and values wrap around (like real 8-bit CPUs).

---

## Instruction Set Architecture (`instructions.py`)

### OpCode Enum

| Opcode | Value | Description |
|--------|-------|-------------|
| `LOAD` | `0x01` | Load value from memory address into A |
| `ADD` | `0x02` | Add value from memory address to A |
| `HALT` | `0xFF` | Stop execution |

### Instruction Class

Represents a decoded instruction with:
- `opcode`: The operation code (1 byte)
- `operands`: List of operand bytes (variable length)

### ISA Class

**Purpose:** Provides instruction decoding and disassembly.

#### `decode(opcode_byte)` Method:

```
Input: Raw opcode byte (e.g., 0x01)
Output: Instruction object or None

Process:
1. Enforce 8-bit width: opcode = opcode % 256
2. Convert to OpCode enum
3. Look up in INSTRUCTION_TABLE
4. Return Instruction with appropriate operand count
```

#### `disassemble(program)` Method:

Converts raw bytes into human-readable format:
```
Input: [0x01, 0x10, 0x02, 0x11, 0xff]
Output: [
    "0000: LOAD 0x10",
    "0002: ADD 0x11", 
    "0004: HALT"
]
```

---

## CPU Module (`cpu.py`)

### CPUState Dataclass

Snapshot of all registers for debugging/dashboard:

```python
@dataclass
class CPUState:
    A: int       # Accumulator (primary arithmetic register)
    B: int       # General purpose register
    C: int       # General purpose register
    PC: int      # Program Counter (next instruction address)
    running: bool # Execution flag
```

### CPU Class

#### Registers:

| Register | Purpose |
|----------|---------|
| A | Accumulator - primary register for arithmetic operations |
| B | General purpose register |
| C | General purpose register |
| PC | Program Counter - points to next instruction in memory |

#### Core Methods:

---

### 1. `fetch() -> int`

**Purpose:** Fetches the next opcode from memory.

```
Algorithm:
1. Read byte at PC from RAM
2. Increment PC by 1 (with 8-bit wrap: PC = (PC + 1) % 256)
3. Return opcode
```

**Why `% 256`?** The PC wraps around after 255, simulating real hardware where the address bus wraps.

---

### 2. `fetch_operand() -> int`

**Purpose:** Fetches an operand byte (address or immediate value) following an opcode.

```
Algorithm:
1. Read byte at PC from RAM
2. Increment PC by 1 (with wrap)
3. Return operand
```

---

### 3. `execute(opcode) -> None`

**Purpose:** Executes the instruction identified by the opcode.

#### Execution Flow by Opcode:

**LOAD:**
```
1. Fetch operand (address) using fetch_operand()
2. Read value from RAM at that address
3. Store in A register (with 8-bit wrap)
4. A = value % 256
```

**ADD:**
```
1. Fetch operand (address) using fetch_operand()
2. Read value from RAM at that address
3. Add to A register with 8-bit overflow
4. A = (A + value) % 256  # Wraps like real hardware
```

**HALT:**
```
1. Set running = False
2. CPU stops fetching new instructions
```

---

### 4. `step() -> CPUState`

**Purpose:** Executes one complete fetch-decode-execute cycle.

```
Algorithm:
1. If not running, return current state
2. Fetch: opcode = fetch()
3. Decode: Convert opcode to OpCode enum
4. Execute: execute(opcode)
5. Return CPUState snapshot
```

---

### 5. `run(max_cycles) -> CPUState`

**Purpose:** Runs the CPU continuously until HALT or max cycles.

```
Algorithm:
1. Loop up to max_cycles times
2. In each iteration:
   a. Check if running flag is False
   b. Call step()
3. Return final CPUState
```

---

## Main Entry Point (`main.py`)

### `load_demo_program(ram)`

Loads a demonstration program:

```
Address  | OpCode | Operand | Instruction
---------|--------|---------|---------------
0x00     | 0x01   | 0x10    | LOAD A, [0x10]  ; Load 42 into A
0x02     | 0x02   | 0x11    | ADD A, [0x11]   ; Add 8 to A
0x04     | 0xFF   | -       | HALT            ; Stop

Data:
0x10 = 42
0x11 = 8
```

Expected result: A = 50 (42 + 8)

---

### `print_dashboard(cpu_state, cycle, ram)`

Displays CPU state after each clock cycle:

```
+-- Cycle 1 ----------------------------------------+
| PC: 0x02  | A: 0x2a ( 42) | B: 0x00 | C: 0x00 |
| Status: RUNNING                                   |
| RAM[0x10]:  42 (42)  | RAM[0x11]:   8 (8)         |
+-------------------------------------------------------+
```

---

### `main()`

```
1. Initialize RAM (256 bytes)
2. Initialize CPU with RAM reference
3. Load demo program into RAM
4. Print disassembled program
5. Print initial memory state
6. Execute loop:
   - Increment cycle counter
   - Call cpu.step()
   - Print dashboard
   - Continue while cpu.running
7. Print final results
```

---

## Execution Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        START                                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  main()                                                    │
│  - Create RAM(256)                                         │
│  - Create CPU(RAM)                                         │
│  - load_demo_program()                                     │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  While cpu.running:                                         │
│    - cycle++                                               │
│    - cpu.step()  ─────────────────────────────────┐         │
└────────────────────────────────────────────────────│────────┘
                                                      │
                                                      ▼
┌──────────────────────────────────────────────────────────────┐
│  cpu.step() = fetch + decode + execute                       │
├──────────────────────────────────────────────────────────────┤
│  1. FETCH:                                                  │
│     opcode = ram.read(PC)                                   │
│     PC = (PC + 1) % 256                                     │
│                                                              │
│  2. DECODE:                                                 │
│     opcode_enum = OpCode(opcode)                            │
│                                                              │
│  3. EXECUTE:                                                │
│     ┌────────────────────────────────────────────────┐      │
│     │ LOAD:                                          │      │
│     │   addr = fetch_operand()                       │      │
│     │   value = ram.read(addr)                       │      │
│     │   A = value % 256                              │      │
│     └────────────────────────────────────────────────┘      │
│     ┌────────────────────────────────────────────────┐      │
│     │ ADD:                                           │      │
│     │   addr = fetch_operand()                       │      │
│     │   value = ram.read(addr)                       │      │
│     │   A = (A + value) % 256                        │      │
│     └────────────────────────────────────────────────┘      │
│     ┌────────────────────────────────────────────────┐      │
│     │ HALT:                                          │      │
│     │   running = False                             │      │
│     └────────────────────────────────────────────────┘      │
└──────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│  print_dashboard(state, cycle, ram)                         │
│  - Show PC, A, B, C, running status                         │
│  - Show RAM[0x10], RAM[0x11] values                         │
└─────────────────────────────────────────────────────────────┘
```

---

## Clock Cycle Breakdown

For the demo program `[LOAD 0x10, ADD 0x11, HALT]`:

| Cycle | PC Before | Instruction | PC After | A Register | Action |
|-------|-----------|-------------|----------|------------|--------|
| 1 | 0x00 | LOAD 0x10 | 0x02 | 42 | Fetched opcode 0x01, operand 0x10, loaded 42 into A |
| 2 | 0x02 | ADD 0x11 | 0x04 | 50 | Fetched opcode 0x02, operand 0x11, added 8 to A (42+8=50) |
| 3 | 0x04 | HALT | 0x05 | 50 | Fetched opcode 0xFF, set running=False |

---

## Key Design Decisions

### 1. 8-bit Enforcement

All arithmetic and addressing uses `% 256` to ensure values stay within 0-255 range. This mimics real hardware where overflow wraps around.

### 2. Modular Design

- Memory is separate from CPU (CPU holds reference to RAM)
- ISA is separate from execution (decode logic in instructions.py)
- Clear separation allows easy extension

### 3. State Snapshot

CPUState dataclass provides immutable snapshot of register state for debugging/dashboard without exposing internal mutable state.

### 4. Dashboard View

Print-based dashboard shows state after each cycle for educational purposes and debugging.

---

## Extending the Emulator

### Adding New Instructions:

1. Add to `OpCode` enum in `instructions.py`:
   ```python
   SUB = 0x03   # New opcode
   ```

2. Add to `ISA.INSTRUCTION_TABLE`:
   ```python
   OpCode.SUB: ('SUB', 1, 'A = (A - RAM[addr]) % 256'),
   ```

3. Add execution logic in `cpu.py` `execute()`:
   ```python
   elif opcode_enum == OpCode.SUB:
       addr = self.fetch_operand()
       value = self.ram.read(addr)
       self.A = (self.A - value) % 256  # 8-bit wrap for subtraction
   ```

### Adding New Registers:

1. Add to `CPUState` dataclass in `cpu.py`
2. Add as attributes in `CPU` class `__init__` and `reset()`
3. Update `state` property to include new register

---

## Summary

This 8-bit CPU emulator demonstrates fundamental concepts:
- **Fetch-Decode-Execute** cycle
- **8-bit arithmetic** with overflow wrapping
- **Memory-mapped** I/O (addresses 0x10, 0x11 hold data)
- **Modular architecture** separating concerns

The implementation is clean, readable, and easily extensible for educational purposes or as a foundation for more complex CPU emulation.