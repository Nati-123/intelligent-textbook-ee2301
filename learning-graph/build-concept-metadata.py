#!/usr/bin/env python3
"""
Build concept-metadata.json for the EE 2301 Learning Graph Viewer.

Combines learning-graph.json (nodes/edges/groups, already generated from the
curated learning-graph.csv DAG) with per-unit glossary.md definitions and a
curated MicroSim map to produce the enriched metadata file consumed by
docs/sims/graph-viewer/script.js (same schema as the Semiconductor Physics
concept-metadata.json: metadata/groups/concepts).
"""
import json
import re
import unicodedata

BASE = ""  # run from docs/learning-graph/

UNITS = [
    (1, 40, "unit1-number-systems", "Number Systems"),
    (41, 90, "unit2-boolean-algebra", "Boolean Algebra"),
    (91, 125, "unit3-applications-boolean-algebra", "Applications of Boolean Algebra"),
    (126, 160, "unit4-minterm-maxterm-expansions", "Minterm and Maxterm Expansions"),
    (161, 200, "unit5-karnaugh-maps", "Karnaugh Maps"),
    (201, 225, "unit6-quine-mccluskey", "Quine-McCluskey Method"),
    (226, 250, "unit7-multi-level-gates", "Multi-Level Gate Circuits"),
    (251, 275, "unit8-combinational-modules", "Combinational Logic Modules"),
    (276, 305, "unit9-sequential-fundamentals", "Sequential Logic Fundamentals"),
    (306, 335, "unit10-sequential-design", "Sequential Circuit Design"),
    (336, 365, "unit11-programmable-logic", "Programmable Logic Devices"),
    (366, 395, "unit12-vhdl", "Introduction to VHDL"),
    (396, 410, "unit13-system-integration", "System Integration"),
]

MICROSIM_MAP = {
    "Analog vs Digital Signals": ["analog-vs-digital-signals"],
    "Base of Number System": ["number-systems-concept-map"],
    "Positional Notation": ["positional-notation-explorer"],
    "Binary to Decimal Conversion": ["base-converter", "base-conversion-walkthrough"],
    "Decimal to Binary Conversion": ["base-converter", "base-conversion-walkthrough"],
    "Octal to Decimal Conversion": ["base-converter"],
    "Decimal to Octal Conversion": ["base-converter"],
    "Hexadecimal to Decimal": ["base-converter"],
    "Decimal to Hexadecimal": ["base-converter"],
    "Binary to Octal Conversion": ["base-converter"],
    "Octal to Binary Conversion": ["base-converter"],
    "Binary to Hexadecimal": ["base-converter"],
    "Hexadecimal to Binary": ["base-converter"],
    "Binary Addition": ["binary-arithmetic-practice", "binary-adder-visualizer"],
    "Binary Subtraction": ["binary-arithmetic-practice"],
    "Overflow Detection": ["overflow-detection-simulator"],
    "Sign Magnitude": ["signed-number-comparison"],
    "Ones Complement": ["signed-number-comparison"],
    "Twos Complement": ["signed-number-comparison"],

    "AND Operation": ["boolean-operations-visualizer"],
    "OR Operation": ["boolean-operations-visualizer"],
    "NOT Operation": ["boolean-operations-visualizer"],
    "AND Gate": ["and-gate-truth-table", "3-input-and-gate"],
    "OR Gate": ["or-gate-truth-table", "3-input-or-gate"],
    "NOT Gate": ["not-gate-truth-table"],
    "Inverter": ["not-gate-truth-table"],
    "NAND Gate": ["nand-gate-truth-table", "3-input-nand-gate"],
    "NOR Gate": ["nor-gate-truth-table", "3-input-nor-gate"],
    "XOR Gate": ["xor-gate-truth-table", "3-input-xor-gate"],
    "XNOR Gate": ["xnor-gate-truth-table"],
    "Buffer Gate": ["buffer-gate-truth-table"],
    "Universal Gates": ["universal-gate-simulator", "nand-nor-converter"],
    "Truth Table": ["truth-table-generator"],
    "Identity Law": ["boolean-laws-explorer"],
    "Null Law": ["boolean-laws-explorer"],
    "Idempotent Law": ["boolean-laws-explorer"],
    "Involution Law": ["boolean-laws-explorer"],
    "Complement Law": ["boolean-laws-explorer"],
    "Commutative Law": ["boolean-laws-explorer"],
    "Associative Law": ["boolean-laws-explorer"],
    "Distributive Law": ["boolean-laws-explorer"],
    "Absorption Law": ["boolean-laws-explorer"],
    "Consensus Theorem": ["boolean-laws-explorer"],
    "DeMorgans First Theorem": ["demorgans-theorem-visualizer"],
    "DeMorgans Second Theorem": ["demorgans-theorem-visualizer"],
    "Algebraic Simplification": ["boolean-simplification-tutor", "boolean-proof-walkthrough"],
    "Sum of Products": ["sop-pos-converter"],
    "Product of Sums": ["sop-pos-converter"],
    "Multiple Input Gates": ["gate-cascade-simulator"],
    "Cascading Gates": ["gate-cascade-simulator"],

    "Circuit Analysis": ["circuit-analysis-synthesis"],
    "Circuit Synthesis": ["circuit-analysis-synthesis"],
    "Word Problems to Boolean": ["word-problem-translator"],
    "Full Adder": ["full-adder-walkthrough"],
    "Ripple Carry Adder": ["binary-adder-visualizer"],
    "Full Subtractor": ["adder-subtractor-builder"],
    "Adder Subtractor Circuit": ["adder-subtractor-builder"],
    "Magnitude Comparator": ["magnitude-comparator"],
    "Parity Generator": ["parity-circuit-simulator"],
    "Parity Checker": ["parity-circuit-simulator"],
    "Code Converter": ["code-converter-demo"],
    "Gray Code": ["binary-gray-converter"],
    "BCD to Binary Converter": ["code-converter-demo"],
    "Binary to Gray Converter": ["binary-gray-converter"],
    "Seven Segment Decoder": ["seven-segment-decoder"],

    "Minterm Expansion": ["minterm-expansion-walkthrough"],
    "Minterm": ["minterm-visualizer"],
    "Minterm to Maxterm": ["minterm-maxterm-converter"],
    "Maxterm to Minterm": ["minterm-maxterm-converter"],
    "Sum of Minterms": ["minterm-visualizer"],
    "Product of Maxterms": ["pi-chart-interactive"],
    "Sigma Notation": ["minterm-visualizer"],
    "Pi Notation": ["pi-chart-interactive"],
    "Dont Care Condition": ["dont-care-optimizer"],
    "Dont Care in SOP": ["dont-care-optimizer"],
    "Dont Care in POS": ["dont-care-optimizer"],
    "Shannon Expansion": ["shannon-expansion-explorer"],
    "Function from Truth Table": ["truth-table-canonical-form"],

    "Karnaugh Map": ["kmap-solver", "kmap-practice-challenge"],
    "Three Variable K-Map": ["kmap-3var-simulator"],
    "K-Map Grouping": ["kmap-simplification-walkthrough"],
    "Prime Implicant": ["prime-implicant-finder"],
    "Essential Prime Implicant": ["prime-implicant-finder"],
    "K-Map SOP Simplification": ["kmap-simplification-walkthrough"],
    "K-Map with Dont Cares": ["kmap-dont-cares"],
    "Using Dont Cares": ["kmap-dont-cares"],

    "Quine-McCluskey Algorithm": ["qm-method-walkthrough", "qm-complete-walkthrough"],
    "Combining Adjacent Minterms": ["qm-combination-simulator"],
    "Grouping by Number of Ones": ["qm-grouping-visualization"],
    "Prime Implicant Chart Construction": ["qm-complete-walkthrough"],
    "Computational Complexity of QM": ["qm-complexity-chart"],

    "Bubble Pushing Technique": ["bubble-pushing-simulator"],
    "Propagation Delay": ["critical-path-delay-explorer"],
    "Critical Path Analysis": ["critical-path-delay-explorer"],
    "Two-Level vs Multi-Level Circuits": ["multi-level-analyzer"],
    "NAND-NAND Realization": ["nand-conversion-walkthrough"],
    "NAND-NOR Mixed Networks": ["nand-nor-converter"],

    "Multiplexer": ["mux-simulator"],
    "MUX Boolean Expression": ["mux-function-walkthrough"],
    "Shannon Expansion for MUX": ["mux-function-walkthrough"],
    "Decoder": ["decoder-simulator"],
    "Priority Encoder": ["priority-encoder-simulator"],
    "Magnitude Comparator Module": ["magnitude-comparator"],
    "Tri-State Buffer": ["tri-state-buffer-truth-table"],

    "SR Latch (NOR)": ["sr-latch-simulator"],
    "SR Latch (NAND)": ["sr-latch-simulator"],
    "D Flip-Flop": ["d-flipflop-simulator"],
    "JK Flip-Flop": ["jk-flipflop-simulator"],
    "Setup Time": ["setup-hold-metastability-explorer"],
    "Hold Time": ["setup-hold-metastability-explorer"],
    "Metastability": ["setup-hold-metastability-explorer"],
    "Timing Diagram": ["timing-diagram-analyzer"],
    "Edge Triggering": ["flipflop-timing-walkthrough"],

    "Shift Register": ["shift-register-simulator", "shift-register-walkthrough"],
    "Binary Up Counter": ["counter-simulator"],
    "Binary Down Counter": ["counter-simulator"],
    "Up-Down Counter": ["counter-simulator"],
    "Modulo-N Counter": ["counter-simulator"],
    "Ring Counter": ["counter-simulator"],
    "Johnson Counter": ["counter-simulator"],
    "Finite State Machine": ["fsm-designer"],
    "Moore Machine": ["moore-mealy-comparison"],
    "Mealy Machine": ["moore-mealy-comparison"],
    "Gray Code State Encoding": ["binary-gray-converter"],
    "FSM Design Procedure": ["fsm-designer", "vending-machine-fsm", "digital-lock-system", "sequence-detector-demo"],
    "Timing Analysis for Sequential Circuits": ["timing-analysis-visualizer"],

    "Fuse Technology": ["programmable-connections"],
    "Antifuse Technology": ["programmable-connections"],
    "SRAM-Based Programming": ["programmable-connections"],
    "ROM": ["rom-architecture"],
    "PLA": ["pla-architecture", "pla-programming-walkthrough"],
    "PAL": ["pla-vs-pal"],
    "PLD Selection Criteria": ["pld-selection-tree"],
    "CPLD": ["cpld-architecture"],
    "FPGA": ["fpga-config-flow"],
    "Configurable Logic Block": ["clb-architecture"],
    "Lookup Table": ["lut-explorer"],
    "FPGA Design Flow": ["fpga-design-flow"],

    "VHDL Design Entity": ["entity-architecture"],
    "Entity Declaration": ["entity-architecture"],
    "Architecture Body": ["entity-architecture"],
    "Dataflow Modeling Style": ["vhdl-modeling-styles"],
    "Behavioral Modeling Style": ["vhdl-modeling-styles"],
    "Structural Modeling Style": ["vhdl-modeling-styles"],
    "VHDL FSM Implementation": ["vhdl-fsm-mapper", "vhdl-fsm-walkthrough", "vhdl-flipflop-patterns"],

    "Top-Down Design Methodology": ["top-down-design-flow", "course-integration-map"],
    "Hierarchical Decomposition": ["hierarchical-alu-design"],
    "Datapath Design": ["datapath-controller", "datapath-controller-walkthrough"],
    "Controller Design": ["datapath-controller", "datapath-controller-walkthrough"],
    "UART Protocol Basics": ["uart-transmitter", "uart-transceiver"],
    "Digital Systems": ["course-structure-tree"],
}


# Hand-written definitions for concepts whose label has no reliable match in the
# per-unit glossary.md files (either no glossary entry exists, or the closest
# fuzzy match was too loose/wrong to use). Written in the same ISO-11179 style
# as the glossary: precise, concise, non-circular.
DEFINITION_OVERRIDES = {
    1: "A system that processes, stores, or transmits information using discrete signal levels rather than continuous quantities, forming the basis of computers and digital electronics.",
    2: "The distinction between continuously varying analog signals and digital signals restricted to a finite set of discrete voltage levels.",
    8: "The number of unique digit symbols a positional number system uses, such as 2 for binary, 8 for octal, or 16 for hexadecimal.",
    16: "The process of finding the decimal value of a binary number by summing the weights of each bit position that contains a 1.",
    17: "The process of expressing a decimal number in base 2, typically found by repeated division by 2 and recording the remainders.",
    18: "The process of finding the decimal value of an octal number by summing each digit multiplied by its positional power of 8.",
    19: "The process of expressing a decimal number in base 8, typically found by repeated division by 8 and recording the remainders.",
    20: "The process of finding the decimal value of a hexadecimal number by summing each digit multiplied by its positional power of 16.",
    21: "The process of expressing a decimal number in base 16, typically found by repeated division by 16 and recording the remainders.",
    22: "The process of converting a binary number to octal by grouping bits in sets of three from the radix point and converting each group to its octal digit.",
    23: "The process of converting an octal number to binary by expanding each octal digit into its three-bit binary equivalent.",
    24: "The process of converting a binary number to hexadecimal by grouping bits in sets of four from the radix point and converting each group to its hex digit.",
    25: "The process of converting a hexadecimal number to binary by expanding each hex digit into its four-bit binary equivalent.",
    30: "Binary representations that encode both the magnitude and the sign (positive or negative) of a number.",
    31: "Binary representations in which all bits contribute to the magnitude, with no bit reserved to indicate sign.",
    33: "A signed number representation in which negative values are formed by inverting every bit of the positive magnitude.",
    34: "A signed number representation in which negative values are formed by inverting every bit of the positive magnitude and adding 1, allowing addition and subtraction to share the same hardware.",
    36: "Adding two's complement numbers using ordinary binary addition, where the sign is handled automatically and any carry out of the most significant bit is discarded.",
    37: "Subtracting two's complement numbers by adding the minuend to the two's complement (negation) of the subtrahend.",
    40: "The span of representable values for a signed number format of a given bit width, bounded by its most negative and most positive encodable values.",
    46: "One of the two possible values, 0 (false) or 1 (true), that a Boolean variable or expression can take.",
    61: "A gate type, such as NAND or NOR, from which any Boolean function can be implemented using only gates of that single type.",
    77: "The Boolean law stating that the complement of a product equals the sum of the complements of its terms.",
    78: "The Boolean law stating that the complement of a sum equals the product of the complements of its terms.",
    86: "The evaluation order of Boolean operators when an expression is not fully parenthesized: NOT before AND, and AND before OR.",
    87: "Grouping symbols used in a Boolean expression to override default operator precedence and explicitly control evaluation order.",
    93: "A physical or schematic realization of a Boolean function using interconnected logic gates.",
    96: "The design process of translating a word description or functional specification into a truth table and then into a logic circuit.",
    97: "The design skill of translating a natural-language description of a digital system's required behavior into a Boolean expression or truth table.",
    98: "Another name for Boolean functions, reflecting their origin in describing the behavior of switching (relay and gate) circuits.",
    99: "A decision point in a digital system with exactly two possible outcomes, modeled naturally by a single Boolean variable.",
    119: "Binary-Coded Decimal, a code that represents each decimal digit (0-9) independently using a 4-bit binary pattern.",
    125: "A Boolean function whose output is not defined for every possible input combination, leaving some input combinations as don't-care conditions.",
    144: "The Boolean function formed by inverting every output value of a given function, exchanging its minterms and maxterms.",
    152: "The process of transforming a sum-of-products expression into an equivalent product-of-sums expression, typically via double complementation and DeMorgan's theorem.",
    153: "The process of transforming a product-of-sums expression into an equivalent sum-of-products expression, typically via double complementation and DeMorgan's theorem.",
    159: "The set of input combinations for which an incompletely specified Boolean function's output is unspecified (don't-care), as distinguished from its on-set and off-set.",
    226: "A comparison of circuits limited to two gate levels (SOP/POS) against circuits with three or more cascaded gate levels, trading speed for reduced gate count.",
    229: "A two-level circuit implementation in which a sum-of-products expression is realized entirely with NAND gates in place of AND and OR gates.",
    230: "A two-level circuit implementation in which a product-of-sums expression is realized entirely with NOR gates in place of OR and AND gates.",
    231: "Multi-level circuits that combine NAND and NOR gates to realize a function more efficiently than a single-gate-type implementation.",
    232: "Multi-level circuits built from a mixture of NOR and NAND gates, used when it reduces the total gate or level count.",
    234: "The systematic conversion of a gate network from one logically equivalent form to another, such as AND/OR to NAND/NAND, using Boolean identities.",
    237: "Circuit structures built from AND-OR-Invert and OR-AND-Invert gates that realize a two-level function in a single physical gate.",
    241: "Restructuring a multi-level circuit's gates and levels to reduce its worst-case propagation delay.",
    243: "Restructuring a multi-level circuit so that no gate exceeds a target number of inputs, typically by introducing extra levels of smaller-fan-in gates.",
    245: "The process of factoring a sum-of-products expression into a multi-level network to reduce gate count or fan-in.",
    246: "The process of factoring a product-of-sums expression into a multi-level network to reduce gate count or fan-in.",
    250: "Evaluating a multi-level circuit implementation by its gate count, literal count, and number of levels to compare design alternatives.",
    255: "The control inputs of a multiplexer that determine which one of its data inputs is routed to the output.",
    256: "The set of input lines to a multiplexer, one of which is selected and passed to the output based on the select lines.",
    257: "The Boolean equation describing a multiplexer's output as the sum of each data input ANDed with its corresponding select-line minterm.",
    258: "A design technique that implements an arbitrary Boolean function directly by wiring its truth table values to the data inputs of a multiplexer.",
    260: "A technique for building a multiplexer with more select lines than a single device supports by cascading smaller multiplexers in a tree structure.",
    266: "A design technique that implements a Boolean function by ORing together the decoder output lines corresponding to the function's minterms.",
    272: "Connecting multiple magnitude comparator modules together, using their cascade inputs/outputs, to compare operands wider than a single comparator supports.",
    273: "A buffer with three possible output states — logic 0, logic 1, and high-impedance (disconnected) — controlled by an enable input, used to share a common bus.",
    274: "A shared set of wires that multiple digital devices connect to, using tri-state outputs so only one device drives the bus at a time.",
    275: "Connecting multiple identical combinational modules, such as adders or comparators, to extend their function to a wider bit width.",
    277: "A circuit element capable of storing one bit of information over time, forming the building block of sequential logic.",
    281: "The forbidden input condition on a latch's set and reset inputs that drives both outputs to the same value, producing an unpredictable next state when the inputs return to their inactive level.",
    286: "The instant a clock signal transitions from one logic level to the other, either rising (0 to 1) or falling (1 to 0).",
    287: "A flip-flop control scheme in which the output changes state only at the instant of a clock edge, rather than throughout the level of the clock.",
    288: "A flip-flop triggering scheme in which state changes occur only on the rising (0-to-1) transition of the clock signal.",
    289: "A flip-flop triggering scheme in which state changes occur only on the falling (1-to-0) transition of the clock signal.",
    298: "Sequential logic in which all state changes are coordinated by a common clock signal.",
    299: "Sequential logic in which state changes can occur at any time in response to input changes, without a common clock signal.",
    304: "The state a sequential circuit will transition to on the next active clock edge, determined by the current state and inputs.",
    305: "A change from one state to another in a sequential circuit, occurring on a clock edge in response to the circuit's inputs.",
    325: "An FSM state assignment scheme that assigns states consecutive binary codes, minimizing the number of flip-flops needed.",
    326: "An FSM state assignment scheme that uses one flip-flop per state, with exactly one flip-flop set to 1 at any time, simplifying next-state logic at the cost of more flip-flops.",
    327: "An FSM state assignment scheme in which adjacent states differ by only one bit, reducing output glitches during state transitions.",
    330: "The combinational logic block in a sequential circuit that generates the circuit's outputs from the current state (Moore) or from the current state and inputs (Mealy).",
    331: "The step-by-step method for designing a finite state machine: derive the state diagram, build the state table, assign state codes, derive next-state and output logic, then implement with flip-flops and gates.",
    332: "Verifying that a sequential circuit's clock period is long enough to satisfy every flip-flop's setup and hold time given the propagation delay of the intervening combinational logic.",
    333: "Treating a counter as a special-case finite state machine whose states are the count values and whose next-state logic increments, decrements, or otherwise sequences those values.",
    336: "An introduction to devices whose internal logic function is configured after manufacture, including ROM, PLA, PAL, CPLD, and FPGA.",
    339: "A reprogrammable technology that configures a device's logic and routing by loading configuration bits into on-chip SRAM cells, used by most FPGAs.",
    340: "Read-Only Memory, a programmable device that implements any Boolean function of n variables using an n-to-2^n decoder to select one of 2^n permanently stored output words.",
    346: "The factors — such as logic capacity, speed, power, cost, and reprogrammability — used to choose among ROM, PLA, PAL, CPLD, and FPGA devices for a design.",
    347: "Complex Programmable Logic Device, a chip containing multiple PAL-like function blocks connected through a programmable interconnect matrix.",
    349: "The programmable routing network inside a CPLD or FPGA that connects logic blocks to each other and to I/O pins.",
    350: "Field-Programmable Gate Array, a device containing an array of configurable logic blocks and programmable routing that can be configured to implement virtually any digital circuit.",
    353: "The programmable circuitry at the periphery of an FPGA or CPLD that connects internal logic to external device pins.",
    354: "The wires and programmable switches within an FPGA that carry signals between configurable logic blocks and I/O blocks.",
    355: "The sequence of steps used to implement a design on an FPGA: design entry, synthesis, place and route, and configuration/programming.",
    357: "The act of loading a configuration (fuse pattern, PAL/PLA pattern, or FPGA bitstream) into a programmable logic device to implement a specific function.",
    358: "The ability to configure or reconfigure a programmable logic device while it remains installed in its target circuit board.",
    359: "A comparison of FPGAs and CPLDs highlighting FPGAs' larger capacity and SRAM-based volatility against CPLDs' smaller capacity and non-volatile, instant-on configuration.",
    360: "The local and general routing resources that connect a configurable logic block's inputs and outputs to the surrounding FPGA fabric.",
    361: "Measures, such as equivalent gate count or number of logic elements, used to describe and compare the amount of logic a programmable device can implement.",
    362: "Verifying that signal paths through an FPGA's configured logic and routing meet the design's required clock speed.",
    364: "A comparison of fixed-function dedicated silicon blocks (hard IP) against synthesizable logic-described functional blocks (soft IP) available on an FPGA.",
    365: "The ways a design can be specified for a programmable logic device, including schematic capture and hardware description languages such as VHDL.",
    367: "VHDL originated from a U.S. Department of Defense program and became the IEEE 1076 standard hardware description language for describing and simulating digital hardware.",
    379: "VHDL statements inside a process that execute in the order they are written, used to describe behavioral logic.",
    382: "The distinction in VHDL between variables, which update immediately within a process, and signals, which update only after a simulation delta delay.",
    384: "A VHDL declaration that specifies the interface (ports) of a previously defined entity so it can be instantiated within another architecture.",
    385: "The VHDL statement that creates one instance of a declared component within an architecture, wiring its ports to local signals.",
    387: "A VHDL construct used during component instantiation to pass parameter values, such as bus width, into a generic-parameterized component.",
    392: "Explicit VHDL functions used to convert a value from one data type to another, such as between std_logic_vector and integer.",
    394: "VHDL statements used in simulation to check a condition and print a diagnostic message if it is violated, commonly used in testbenches.",
    397: "Breaking a complex digital system into smaller, more manageable subsystems and modules, each designed and verified independently.",
    399: "Designing the finite state machine that generates the control signals sequencing a datapath's operations.",
    401: "Signals generated by a controller that direct a datapath's operations, such as enabling a register load or selecting a multiplexer input.",
    402: "Signals generated by a datapath that report conditions, such as zero or overflow, back to the controller to influence its next state.",
    403: "Algorithmic State Machine chart, a flowchart-like diagram that describes an FSM's states, conditional decisions, and datapath actions.",
    404: "The allocation of a system's total clock period among the various delay sources (logic, routing, setup time) that a signal path must satisfy.",
    407: "The process of confirming that a completed digital system meets its specification, through simulation, testing, and formal or informal checking.",
    410: "The process of locating and correcting design errors in a complete digital system, often using simulation waveforms, test vectors, or on-chip debugging tools.",

    # Sub-concepts whose fuzzy match collapsed onto an overly generic parent term
    252: "A multiplexer with two data inputs and a single select line that chooses which input is passed to the output.",
    253: "A multiplexer with four data inputs and two select lines that choose which one input is passed to the output.",
    254: "A multiplexer with eight data inputs and three select lines that choose which one input is passed to the output.",
    262: "A decoder with two inputs that activates exactly one of its four output lines based on the binary input code.",
    263: "A decoder with three inputs that activates exactly one of its eight output lines based on the binary input code.",
    264: "A decoder with an additional enable input that must be asserted for any output line to activate, allowing decoders to be cascaded or gated.",
    265: "The technique of combining smaller decoders and enable logic to build a decoder with more inputs and output lines than a single device provides.",
    309: "A shift register with a serial input and a serial output, shifting one bit in and one bit out each clock cycle.",
    310: "A shift register that accepts data one bit at a time on a serial input and makes all stored bits available simultaneously on parallel outputs.",
    311: "A shift register that loads all bits simultaneously through parallel inputs and then shifts them out one bit at a time on a serial output.",
    312: "A shift register that loads all bits simultaneously through parallel inputs and outputs all bits simultaneously through parallel outputs, functioning as a simple register.",
    313: "A sequential circuit composed of flip-flops that advances through its count sequence in increasing numerical order on each active clock edge.",
    314: "A sequential circuit composed of flip-flops that advances through its count sequence in decreasing numerical order on each active clock edge.",
    368: "The fundamental VHDL design unit, consisting of an entity declaration (the interface) paired with one or more architecture bodies (the implementation).",
    391: "The built-in logical, arithmetic, relational, and concatenation operators VHDL provides for use in signal assignments and expressions.",
    395: "The standard VHDL coding pattern for a finite state machine: a state signal of an enumerated type, a clocked process for state transitions, and combinational (or a second process) logic for next-state and output logic.",
    370: "The part of a VHDL entity declaration that lists each port's name, direction (mode), and data type.",
    371: "The direction keywords (in, out, inout, buffer) used in a VHDL port declaration to specify how signals flow through an entity's interface.",
    386: "The part of a VHDL component instantiation that connects each port of the instantiated component to a signal in the enclosing architecture.",
    398: "Designing the portion of a digital system containing functional units such as registers, multiplexers, and ALUs that perform the actual data processing.",
    400: "The system design decision of dividing a digital system into a datapath that processes data and a controller that sequences the datapath's operations.",

    # Final polish pass: near-duplicate general/specific pairs given distinct definitions
    62: "The standard schematic shapes used to represent each type of logic gate in a circuit diagram.",
    63: "The ANSI/IEEE standard distinctive schematic shapes (as opposed to rectangular shapes) used to represent each type of logic gate.",
    155: "A theorem expressing a Boolean function as a sum of two cofactors, each restricted to one value of a chosen expansion variable.",
    259: "The application of Shannon's expansion theorem to implement a Boolean function directly with a multiplexer, using the expansion variable as the select input and the cofactors as the data inputs.",
    244: "A multi-level optimization technique that extracts common factors from a two-level sum-of-products expression to reduce total gate and literal count.",
    247: "The application of Boolean algebra identities, such as the distributive law, to manually factor an expression into a more compact multi-level form.",
    268: "An encoder that accepts multiple simultaneously active inputs and produces the binary code of the highest-priority (typically highest-numbered) active input.",
    269: "A status output on a priority encoder that indicates whether any input is currently active, distinguishing a valid all-zero output code from the case where no input is asserted.",
    279: "An SR latch built from two cross-coupled NOR gates, where Set=1 forces Q=1 and Reset=1 forces Q=0, with S=R=0 holding the current state.",
    280: "An SR latch built from two cross-coupled NAND gates using active-low inputs, where asserting S with 0 sets the output and asserting R with 0 resets it, with both inputs at 1 holding the current state.",
    308: "A sequential circuit consisting of a chain of flip-flops where each flip-flop transfers its stored bit to the next flip-flop on every clock edge, shifting data through the register.",
    334: "Practical uses of shift registers, including serial-to-parallel data conversion, delay lines, and pseudo-random sequence generation.",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


TAG_RE = re.compile(r"<[^>]+>")
STOPWORDS = {"of", "the", "a", "an", "in", "for", "to", "and", "or", "with", "vs", "on"}


def strip_tags(s):
    return TAG_RE.sub("", s).strip()


def load_glossary(path):
    """Return {normalized-term: (original-term, definition)} for one unit's glossary.md"""
    text = open(path, encoding="utf-8").read()
    entries = re.findall(
        r'<strong[^>]*>([^<]+)</strong>\s*—\s*(.*?)</p>', text, re.DOTALL
    )
    out = {}
    for term, definition in entries:
        term = term.strip()
        out[norm(term)] = (term, strip_tags(definition).strip())
    return out


def word_set(s):
    return {w for w in norm(s).split() if w not in STOPWORDS}


def fuzzy_match(label, gloss):
    """Find the best glossary entry for label within one unit's glossary dict."""
    key = norm(label)
    if key in gloss:
        return gloss[key]

    label_words = word_set(label)
    if not label_words:
        return None

    best = None
    best_score = 0.0
    for norm_term, (term, definition) in gloss.items():
        term_words = word_set(term)
        if not term_words:
            continue
        if label_words.issubset(term_words) or term_words.issubset(label_words):
            diff = abs(len(label_words) - len(term_words))
            if diff <= 2:
                score = 1.0 - diff * 0.01
                if score > best_score:
                    best_score = score
                    best = (term, definition)
                continue
        inter = len(label_words & term_words)
        union = len(label_words | term_words)
        jaccard = inter / union if union else 0
        if jaccard >= 0.6 and jaccard > best_score:
            best_score = jaccard
            best = (term, definition)
    return best


def main():
    graph = json.load(open("learning-graph.json", encoding="utf-8"))
    nodes = graph["nodes"]
    edges = graph["edges"]
    groups = graph["groups"]

    node_by_id = {n["id"]: n for n in nodes}

    # prerequisites (this concept depends on -> "to") and dependents (reverse)
    prereqs = {n["id"]: [] for n in nodes}
    dependents = {n["id"]: [] for n in nodes}
    for e in edges:
        prereqs[e["from"]].append(e["to"])
        dependents[e["to"]].append(e["from"])
    for d in (prereqs, dependents):
        for k in d:
            d[k].sort()

    # id -> (chapter num, dir, title)
    id_to_unit = {}
    for i, (lo, hi, dirname, title) in enumerate(UNITS, start=1):
        for cid in range(lo, hi + 1):
            id_to_unit[cid] = (i, dirname, title)

    # Load all glossaries keyed by unit dir
    glossaries = {}
    for (_, _, dirname, _) in UNITS:
        path = f"../{dirname}/glossary.md"
        try:
            glossaries[dirname] = load_glossary(path)
        except FileNotFoundError:
            glossaries[dirname] = {}

    unmatched = []
    fuzzy_hits = []
    concepts = {}
    for n in nodes:
        cid = n["id"]
        label = n["label"]
        group = n["group"]
        chapter, dirname, title = id_to_unit[cid]
        gloss = glossaries[dirname]

        matched_term = None
        if cid in DEFINITION_OVERRIDES:
            definition = DEFINITION_OVERRIDES[cid]
        else:
            match = fuzzy_match(label, gloss)
            if match is not None:
                matched_term, definition = match
            else:
                unmatched.append((cid, label, dirname))
                definition = f"A concept in the {groups[group]['classifierName']} area of Digital System Design (EE 2301): {label}."
        if matched_term is not None and norm(matched_term) != norm(label):
            fuzzy_hits.append((cid, label, matched_term))

        concepts[str(cid)] = {
            "id": cid,
            "label": label,
            "group": group,
            "category": groups[group]["classifierName"],
            "definition": definition,
            "chapter": chapter,
            "chapterTitle": title,
            "chapterDir": dirname,
            "chapterUrl": f"../../{dirname}/",
            "glossaryUrl": f"../../{dirname}/glossary/",
            "quizUrl": f"../../{dirname}/quiz/",
            "problemsUrl": f"../../{dirname}/problems/",
            "challengeUrl": f"../../{dirname}/challenge/",
            "prerequisites": prereqs[cid],
            "dependents": dependents[cid],
            "microsims": MICROSIM_MAP.get(label, []),
        }

    out = {
        "metadata": graph["metadata"],
        "groups": groups,
        "concepts": concepts,
    }
    json.dump(out, open("concept-metadata.json", "w", encoding="utf-8"), indent=2)

    print(f"Wrote concept-metadata.json with {len(concepts)} concepts")
    print(f"Fuzzy-matched (label != glossary term): {len(fuzzy_hits)}")
    for cid, label, term in fuzzy_hits:
        print(f"  {cid}: {label!r} <- {term!r}")
    print(f"Unmatched glossary definitions: {len(unmatched)}")
    for cid, label, dirname in unmatched:
        print(f"  {cid}: {label} ({dirname})")


if __name__ == "__main__":
    main()
