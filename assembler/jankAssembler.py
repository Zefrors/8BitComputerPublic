import sys

regs = {"R0": 0, "R1": 1, "R2": 2, "R3": 3}

byteSizes = {"ADD": 1, "AND": 1, "OR": 1, "MOV": 1, "LD": 2,
             "JMP": 2, "BRZ": 2, "BRNZ": 2, "BRC": 2, "BRNC": 2,
             "BRAL": 2, "BRNAL": 2, "BRH": 2, "BRNH": 2,
             "COMP": 1, "NOT": 1, "LSH": 1, "RSH": 1,
             "NOP": 1, "ST": 2, "OUT": 1, "LDM": 2}

class program:
    def __init__(self, ramSize = 256):
        self.data = [0] * ramSize
        self.addr = 0
        self.labels = {}
        self.ln = 0

    # TODO: Make this work with expressions
    def fromLabel(self, s):
        try:
            a = int(s, 0)
        except ValueError:
            try:
                a = self.labels[s.upper()] - 1
            except KeyError:
                print(f"FATAL ERROR ({self.ln}): {s} is not a defined label")
                sys.exit()
        # loop back around to 0 if jumping to 256
        if a < 0:
            a = 255
        return a & 0xff

    def addByte(self, byte):
        self.data[self.addr] = byte
        self.addr = self.addr + 1

    def addBytes(self, byteList):
        for byte in byteList:
            self.addByte(byte)

    # TODO: make this work for expressions with eval()
    def toInt(self, a):
        try:
            b = int(a, 0)
        except ValueError:
            print(f"FATAL ERROR ({self.ln}): {a} cannot be interpreted as an integer...")
            sys.exit()
        else:
            if b > 255:
                b = b & 0xff
                print(f"WARNING ({self.ln}): {a} is cast to 8-bit integer {b}")
            return b

    def toReg(self, a):
        try:
            b = regs[a]
        except KeyError:
            print(f"FATAL ERROR ({self.ln}): {a} cannot be interpreted as a register...")
            sys.exit()
        else:
            return b

    def removeComment(self, line):
        i = line.find(";")
        if i == 0:
            return None
        if i > 0:
            line = line[:i]
        return line

    def addLabels(self, line):
        self.ln = self.ln + 1
        line = line.strip()
        line = self.removeComment(line)
        if not line:
            return
        operands = line.split()
        op = operands[0].upper()

        if op[0] == '.':
            if op[1:] == "ORG":
                self.addr = self.fromLabel(operands[1].upper())
            if op[1:] == "DATA":
                for byte in operands[1:]:
                    self.addByte(int(byte, 0))
            return

        if op[-1] == ':':
            self.labels[op[:-1]] = self.addr
        else:
            try:
                self.addr = self.addr + byteSizes[op]
            except KeyError:
                print(f"FATAL ERROR ({self.ln}): {op} is not a valid operation")
                sys.exit()

    def decode(self, line):
        self.ln = self.ln + 1
        line = line.strip()
        line = self.removeComment(line)
        if not line:
            return
        operands = line.split()
        op = operands[0].upper()

        opf = 0
        ops = 0

        if len(operands) > 1:
            opf = operands[1].upper()
            if len(operands) > 2:
                opf = operands[1].rstrip(',').upper()
                ops = operands[2].upper()

        if op[-1] == ':':
            return

        if op[0] == '.':
            if op[1:] == "ORG":
                self.addr = self.fromLabel(opf)
            if op[1:] == "DATA":
                for byte in operands[1:]:
                    self.addByte(int(byte, 0))

        elif op == "JMP":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected argument after JMP")
                sys.exit()
            self.addBytes([0x40, self.fromLabel(opf)])

        elif op == "NOP":
            self.addBytes([0x00])

        elif op == "ST":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after ST")
                sys.exit()
            self.addBytes([((0x03 << 4) | (self.toReg(opf) << 2)), self.toInt(ops)])

        elif op == "LD":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after LD")
                sys.exit()
            self.addBytes([((0x02 << 4) | (self.toReg(opf) << 2)), self.toInt(ops)])

        elif op == "ADD":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after ADD")
                sys.exit()
            self.addBytes([((0x0d << 4) | (self.toReg(opf) << 2) | self.toReg(ops))])

        elif op == "AND":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after AND")
                sys.exit()
            self.addBytes([((0x0e << 4) | (self.toReg(opf) << 2) | self.toReg(ops))])

        elif op == "COMP":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after COMP")
                sys.exit()
            self.addBytes([((0x0f << 4) | (self.toReg(opf) << 2) | self.toReg(ops))])

        elif op == "OR":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after OR")
                sys.exit()
            self.addBytes([((0x0c << 4) | (self.toReg(opf) << 2) | self.toReg(ops))])

        elif op == "LSH":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after LSH")
                sys.exit()
            self.addBytes([((0x0a << 4) | (self.toReg(opf) << 2))])

        elif op == "RSH":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after RSH")
                sys.exit()
            self.addBytes([((0x0b << 4) | (self.toReg(opf) << 2))])

        elif op == "NOT":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after NOT")
                sys.exit()
            self.addBytes([((0x09 << 4) | (self.toReg(opf) << 2))])

        elif op == "BRZ":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRC")
                sys.exit()
            self.addBytes([(0x50 | 0x00), self.fromLabel(opf)])

        elif op == "BRNZ":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRNZ")
                sys.exit()
            self.addBytes([(0x50 | 0x02), self.fromLabel(opf)])

        elif op == "BRC":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRC")
                sys.exit()
            self.addBytes([(0x50 | 0x04), self.fromLabel(opf)])

        elif op == "BRNC":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRNC")
                sys.exit()
            self.addBytes([(0x50 | 0x06), self.fromLabel(opf)])

        elif op == "BRAL":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRAL")
                sys.exit()
            self.addBytes([(0x50 | 0x08), self.fromLabel(opf)])

        elif op == "BRNAL":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRNAL")
                sys.exit()
            self.addBytes([(0x50 | 0x0A), self.fromLabel(opf)])

        elif op == "BRH":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRH")
                sys.exit()
            self.addBytes([(0x50 | 0x0C), self.fromLabel(opf)])

        elif op == "BRNH":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 argument after BRNH")
                sys.exit()
            self.addBytes([(0x50 | 0x0E), self.fromLabel(opf)])

        elif op == "MOV":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after MOV")
                sys.exit()
            self.addBytes([0x70 | (self.toReg(opf) << 2) | (self.toReg(ops))])

        elif op == "OUT":
            if len(operands) != 2:
                print(f"FATAL ERROR ({self.ln}): expected 1 arguments after OUT")
                sys.exit()
            self.addBytes([0x60 | (self.toReg(opf) << 2)])

        elif op == "LDM":
            if len(operands) != 3:
                print(f"FATAL ERROR ({self.ln}): expected 2 arguments after LDM")
                sys.exit()
            self.addBytes([0x0c | (self.toReg(opf)), self.toInt(ops)])

        else:
            print(f"{op} is not a valid operation.")

def main(argv):
    if len(argv) != 3:
        print("FATAL ERROR: expected assembler use is python3 ghettoAssembler.py [assemblyfile.jasm] [output.bin]")
        sys.exit()

    p = program()

    # read for labels
    try:
        with open(argv[1], "r") as fp:
            while True:
                line = fp.readline()
                if not line:
                    break
                p.addLabels(line)
    except FileNotFoundError:
        print(f"FATAL ERROR: cannot find file {argv[1]}")
        sys.exit()
    except IOError:
        print(f"FATAL ERROR: error reading file {argv[1]}")
        sys.exit()

    p.ln = 0
    p.addr = 0
    # actually decode it
    try:
        with open(argv[1], "r") as fp:
            while True:
                line = fp.readline()
                if not line:
                    break
                p.decode(line)
    except FileNotFoundError:
        print(f"FATAL ERROR: cannot find file {argv[1]}")
        sys.exit()
    except IOError:
        print(f"FATAL ERROR: error reading file {argv[1]}")
        sys.exit()

    with open(argv[2], "w") as fp:
        p.data = [hex(d) for d in p.data]
        print(p.data)
        # fp.write(bytes(p.data))
        print("v2.0 raw", file=fp, end='\n')
        for d in p.data:
            print(d[2:]+" ", file=fp, end='')


if __name__ == "__main__":
    main(sys.argv)
