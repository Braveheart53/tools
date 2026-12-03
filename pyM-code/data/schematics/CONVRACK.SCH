#
# File: CONVRACK.SCH
#
# A Schematic file for the GBT Converter Rack control panel under "M.EXE"
#
#
# 7-21-95  W. GRAMMER
# 7-9-96   J. RAY
# 10-8-97  W. GRAMMER - modified for alternate converter arrangement
#

#
#
# Schematic 1   - CONVERTER RACK MAIN MENU
#

SCHEMATIC,SCH1, TITLE=Converter Rack, WIDTH=.976, HEIGHT=.713

TEXT,    TXT0, TEXT=CONVERTER RACK MAIN MENU,   X=.487, Y=.037


# Converter Selection Boxes
BOX,     B30,  X1=.075, Y1=.100, X2=.225, Y2=.150, HIDEREF, LINK=SCH3
TEXT,    TXT1, TEXT=IF CONVERTER, X=.150, Y=.112
TEXT,    TXT2, TEXT=1 AND 5,      X=.150, Y=.137

BOX,     B31,  X1=.300, Y1=.100, X2=.450, Y2=.150, HIDEREF, LINK=SCH4
TEXT,    TXT3, TEXT=IF CONVERTER, X=.375, Y=.112
TEXT,    TXT4, TEXT=2 AND 6,      X=.375, Y=.137

BOX,     B32,  X1=.525, Y1=.100, X2=.675, Y2=.150, HIDEREF, LINK=SCH5
TEXT,    TXT5, TEXT=IF CONVERTER, X=.600, Y=.112
TEXT,    TXT6, TEXT=3 AND 7,      X=.600, Y=.137

BOX,     B33,  X1=.750, Y1=.100, X2=.900, Y2=.150, HIDEREF, LINK=SCH6
TEXT,    TXT7, TEXT=IF CONVERTER, X=.825, Y=.112
TEXT,    TXT8, TEXT=4 AND 8,      X=.825, Y=.137

# Power Supply Monitors
FIELD,   PSP15, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
		X1=.275,  Y1=.380, X2=.450, Y2=.430, HIDEREF
TEXT,    TXT17, TEXT=+15V POWER SUPPLY, X=.160, Y=.405
TEXT,    TXT18, TEXT=(V), X=.480, Y=.405

FIELD,   PSN15, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
		 X1=.275,  Y1=.440, X2=.450, Y2=.490, HIDEREF
TEXT,    TXT50,  TEXT=-15V POWER SUPPLY, X=.160, Y=.465
TEXT,    TXT52,  TEXT=(V), X=.480, Y=.465

FIELD,   PSP5,   FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
		 X1=.275, Y1=.500, X2=.450, Y2=.550,  HIDEREF
TEXT,    TXT51,  TEXT=+5V POWER SUPPLY,  X=.165, Y=.525
TEXT,    TXT53,  TEXT=(V), X=.480, Y=.525

# X21 Multiplier Status Monitor
FIELD,   FAULT, FTYPE=STRING, NCHAR=6, OUTLINED, 3D, 
		X1=.400, Y1=.225, X2=.550, Y2=.275, HIDEREF
TEXT,    TXT21, TEXT=X21 MULTIPLIER STATUS, X=.475, Y=.200

# Some Control Buttons
BUTTON,  B13,   TEXT=Update, OUTLINED, x1=.650, y1=.400, x2=.800, y2=.450

BUTTON,  B14,   TEXT=Poll, TOGGLE, OUTLINED, x1=.650, y1=.475, x2=.800, y2=.525

#
# Schematic 3 - IF Converters 1 and 5
#

SCHEMATIC,SCH3, TITLE=CONVERTER 1, WIDTH=.976, HEIGHT=.7

# Some control Buttons
BUTTON,  B1,   TEXT=Update, OUTLINED, x1=.575, y1=.025, x2=.675, y2=.075

BUTTON,  B2,   TEXT=Poll, TOGGLE, OUTLINED, x1=.690, y1=.025, x2=.810, y2=.075

BUTTON,  B3,   TEXT=Init, OUTLINED, x1=.825, y1=.025, x2=.925, y2=.075


# Converter Selection Boxes
BOX,     B001, X1=.025,  Y1=.025, X2=.175, Y2=.065, HIDEREF, LINK=SCH1
TEXT,    TXT1, TEXT=RETURN TO,    X=.100, Y=.039
TEXT,    TXT2, TEXT=MAIN MENU,    X=.100, Y=.056

BOX,     B002, X1=.025,  Y1=.077, X2=.175, Y2=.117, HIDEREF, LINK=SCH4
TEXT,    TXT3, TEXT=CONVERTERS,  X=.100, Y=.091
TEXT,    TXT4, TEXT=2 AND 6,     X=.100, Y=.108

BOX,     B003, X1=.190,  Y1=.025, X2=.340, Y2=.065, HIDEREF, LINK=SCH5
TEXT,    TXT5, TEXT=CONVERTERS,  X=.265, Y=.039
TEXT,    TXT6, TEXT=3 AND 7,     X=.265, Y=.056

BOX,     B004, X1=.190,  Y1=.077, X2=.340, Y2=.117, HIDEREF, LINK=SCH6
TEXT,    TXT7, TEXT=CONVERTERS,  X=.265, Y=.091
TEXT,    TXT8, TEXT=4 AND 8,     X=.265, Y=.108

# Some voltage monitors
FIELD,   PSP15,FTYPE=REAL, NCHAR=6, OUTLINED,  X1=.450, Y1=.015,
						  X2=.550, Y2=.035
FIELD,   PSN15,FTYPE=REAL, NCHAR=6, OUTLINED,  X1=.450, Y1=.037,
						  X2=.550, Y2=.057
FIELD,   PSP5, FTYPE=REAL, NCHAR=6, OUTLINED,  X1=.450, Y1=.059,
						  X2=.550, Y2=.079
TEXT,    TXT55, TEXT=+15V, X=.420, Y=.025
TEXT,    TXT56, TEXT=-15V, X=.418, Y=.047
TEXT,    TXT57, TEXT=+5V, X=.418, Y=.069


# X21 Multiplier Status Monitor
FIELD,   FAULT,FTYPE=STRING, NCHAR=6, OUTLINED,  X1=.450, Y1=.084,
						 X2=.550, Y2=.104
TEXT,    TXT58, TEXT=X21, X=.420, Y=.094


//**************** IF CONVERTER #1 *****************//

TEXT,    TXT10, TEXT=A,  X=.025, Y=.177
TEXT,    TXT11, TEXT=B,  X=.025, Y=.202
TEXT,    TXT25, TEXT=CONVERTER 1, X=.125, Y=.150

# SPDT Input Switch
SPDTSW,  S1,    X1=.050, Y1=.177, X2=.075, Y2=.202,ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.220
LINE,    L1,    X=.075,  Y=.190,  X=.100,  Y=.190

#Mixer and LO2 Synthesizer #1
MIXER,   MX2,   X=.125,  Y=.190,  RADIUS=.025, HIDEREF, IS_INVERTIBLE
LINE,    L2,    X=.150,  Y=.190,  X=.175,  Y=.190
LINE,    L48,   X=.125, Y=.215, X=.125, Y=.270
LINE,    L49,   HARROW, X=.125, Y=.270, X=.125, Y=.269
TEXT,    TXT24, TEXT=LO2, X=.125, Y=.290
TEXT,    TXT27, TEXT=SYNTHESIZER 1, X=.125, Y=.305

# LO2 Control fields
FIELD,   SC1A,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		   MIN=10.0, MAX=18.0, X1=.045, Y1=.315, X2=.180, Y2=.340
TEXT,    TXT30, TEXT=(GHZ), X=.220, Y=.3275

FIELD,   SC1B,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		   MIN=-119.9, MAX=15.0, X1=.045, Y1=.350, X2=.180, Y2=.375
TEXT,    TXT31, TEXT=(dBm), X=.220, Y=.3625

# Bandpass Filter
BOX,     B100,  X1=.175, Y1=.165, X2=.300, Y2=.215, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.180
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.200
LINE,    L3,    X=.300,  Y=.190, X=.325, Y=.190

# -5 V Supply
FIELD, SUPPLY_1, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.225, X2=.300, Y2=.245
TEXT, TS1, TEXT=-5V:, X=.195, Y=.235

# Amplifier
AMP,     A1,    X1=.325, Y1=.165, X2=.375, Y2=.215, HIDEREF
LINE,    L4,    X=.375,  Y=.190,  X=.400,  Y=.190

# Mixer and LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.190,  X=.475,  Y=.190
LINE,    L46,   X=.425,  Y=.215,  X=.425, Y=.270
LINE,    L47,   HARROW, X=.425, Y=.270, X=.425, Y=.269
TEXT,    TXT23, TEXT=LO3, X=.425, Y=.290

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.165, X2=.525, Y2=.215, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.180
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.200
LINE,    L6,    X=.525,  Y=.190,  X=.550,  Y=.190

# Amplifier
AMP,     A2,    X1=.550, Y1=.165, X2=.600, Y2=.215, HIDEREF
LINE,    L7,    X=.600,  Y=.190,  X=.625,  Y=.190

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.165, X2=.650, Y2=.215
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.165, X2=.662, Y2=.215

FIELD,   AT1,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.127, X2=.700, Y2=.152

# 10dB Directional Coupler and attenuator
LINE,    L8,    X=.650, Y=.190,  X=.741, Y=.190
BOX,     B105,  HIDEREF, X1=.670, Y1=.175, X2=.720, Y2=.205
LINE,    L9,    X=.675, Y=.194, X=.690, Y=.194
LINE,    L10,   X=.690, Y=.194, X=.690, Y=.240
LINE,    L11,   X=.690, Y=.240, X=.450, Y=.240
LINE,    L12,   X=.450, Y=.240, X=.450, Y=.315
LINE,    L13,   X=.450, Y=.315, X=.527, Y=.315
ATTEN1,  ATT101, HIDEREF, X1=.465, Y1=.290, X2=.515, Y2=.340
BOX,     B104,   HIDEREF, X1=.477, Y1=.280, X2=.502, Y2=.350

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.527, Y1=.300, X2=.552, Y2=.330
LINE,    L105, X=.552, Y=.300, X=.552, Y=.330
# end of diode

LINE,    L106, HARROW, X=.552, Y=.315, X=.595, Y=.315
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.285
FIELD,   AP1,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.302, x2=.720, y2=.327

# SP4T Output Selection Switch
SPNTSW,  S2,    NTHROWS=4, X1=.745, Y2=.215, X2=.765, Y1=.165, HIDEREF
TEXT,    TXT26, TEXT=SW2, X=.755, Y=.228

# Line to Output J3
LINE,    L14,   X=.765,  Y=.165, X=.785, Y=.165
LINE,    L15,   X=.785,  Y=.165, X=.785, Y=.115
LINE,    L16,   HARROW,  X=.785,  Y=.115, X=.915, Y=.115
TEXT,    TXT16, TEXT=J3, X=.940, Y=.115

# Line and Bandpass Filter to Output J4
LINE,    L17,    X=.765,  Y=.181, X=.800, Y=.181
LINE,    L18,    X=.800,  Y=.181, X=.800, Y=.150
LINE,    L19,    X=.800,  Y=.150, X=.815, Y=.150
BOX,     B104,   HIDEREF, X1=.815, Y1=.170, X2=.890, Y2=.130
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.140
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.158
LINE,    L20,    HARROW,  X=.890,  Y=.150, X=.915, Y=.150
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.150

# Line to Output J9
LINE,    L21,   HARROW,  X=.765, Y=.198, X=.915, Y=.198
TEXT,    TXT18, TEXT=J9, X=.940, Y=.198

# Line to Low Pass Filter and Power Divider
LINE,    L22,    X=.765, Y=.215, X=.800, Y=.215
LINE,    L23,    X=.800, Y=.215, X=.800, Y=.240
LINE,    L24,    X=.800, Y=.240, X=.815, Y=.240
BOX,     B105,   HIDEREF, X1=.815, Y1=.260, X2=.890, Y2=.220
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.230
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.248
LINE,    L25,    X=.890, Y=.240, X=.897, Y=.240
LINE,    L26,    X=.897, Y=.240, X=.897, Y=.270
LINE,    L27,    X=.897, Y=.270, X=.750, Y=.270
LINE,    L28,    X=.750, Y=.270, X=.750, Y=.335
LINE,    L29,    X=.750, Y=.335, X=.780, Y=.335
BOX,     B106,   HIDEREF, X1=.780, Y1=.308, X2=.835, Y2=.360
PWRDIV,  PD1,    X1=.780, Y1=.315, X2=.825, Y2=.355, HIDEREF

# Line to Amplifier to Output J5
LINE,    L30,    X=.825, Y=.315, X=.840, Y=.315
LINE,    L31,    X=.840, Y=.315, X=.840, Y=.295
LINE,    L32,    X=.840, Y=.295, X=.870, Y=.295
AMP,     A6,     X1=.870, Y1=.285, X2=.895, Y2=.305, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.295, X=.915, Y=.295
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.295

# Line to Amplifier to Output J6
LINE,    L34,   X=.797, Y=.335, X=.810, Y=.325
LINE,    L35,   X=.810, Y=.325, X=.870, Y=.325
AMP,     A5,    X1=.870, Y1=.315, X2=.895, Y2=.335, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.325, X=.915, Y=.325
TEXT,    TXT20, TEXT=J6, X=.940, Y=.325

# Line to Amplifier to Output J7
LINE,    L37,   X=.797, Y=.335, X=.810, Y=.345
LINE,    L38,   X=.810, Y=.345, X=.850, Y=.345
LINE,    L39,   X=.850, Y=.345, X=.850, Y=.350
LINE,    L40,   X=.850, Y=.350, X=.870, Y=.350
AMP,     A4,    X1=.870, Y1=.340, X2=.895, Y2=.360, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.350, X=.915, Y=.350
TEXT,    TXT21, TEXT=J7, X=.940, Y=.350

# Line to Amplifier to Output J8
LINE,    L42,   X=.825, Y=.355, X=.840, Y=.355
LINE,    L43,   X=.840, Y=.355, X=.840, Y=.375
LINE,    L44,   X=.840, Y=.375, X=.870, Y=.375
AMP,     A3,    X1=.870, Y1=.365, X2=.895, Y2=.385, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.375, X=.915, Y=.375
TEXT,    TXT22, TEXT=J8, X=.940, Y=.375


//**************** IF CONVERTER #5 *****************//

TEXT,    TXT10, TEXT=A,  X=.025, Y=.472
TEXT,    TXT11, TEXT=B,  X=.025, Y=.497
TEXT,    TXT24, TEXT=CONVERTER 5, X=.125, Y=.445

# SPDT Input Switch
SPDTSW,  S3,    X1=.050, Y2=.497, X2=.075, Y1=.472, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.515
LINE,    L1,    X=.075,  Y=.485,  X=.100,  Y=.485

# Mixer and line to LO2 Synthesizer #1
MIXER,   MX2,   X=.125,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.485,  X=.175,  Y=.485
LINE,    L46,   X=.125,  Y=.510,  X=.125, Y=.565
LINE,    L47,   HARROW, X=.125, Y=.565, X=.125, Y=.564
TEXT,    TXT23, TEXT=LO2, X=.125, Y=.584
TEXT,    TXT28, TEXT=SYNTHESIZER 1, X=.125, Y=.599

# Bandpass Filter
BOX,     B100,  X1=.175, Y1=.460, X2=.300, Y2=.510, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.475
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.495
LINE,    L3,    X=.300,  Y=.485, X=.325, Y=.485

# -5 V Supply
FIELD, SUPPLY_2, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.525, X2=.300, Y2=.545
TEXT, TS1, TEXT=-5V:, X=.195, Y=.535


# Amplifier
AMP,     A1,    X1=.325, Y1=.460, X2=.375, Y2=.510, HIDEREF
LINE,    L4,    X=.375,  Y=.485,  X=.400,  Y=.485

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.485,  X=.475,  Y=.485
LINE,    L48,   X=.425,  Y=.510,  X=.425, Y=.565
LINE,    L49,   HARROW, X=.425, Y=.565, X=.425, Y=.564
TEXT,    TXT24, TEXT=LO3, X=.425, Y=.585

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.460, X2=.525, Y2=.510, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.475
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.495
LINE,    L6,    X=.525,  Y=.485,  X=.550,  Y=.485

# Amplifier
AMP,     A2,    X1=.550, Y1=.460, X2=.600, Y2=.510, HIDEREF
LINE,    L7,    X=.600,  Y=.485,  X=.625,  Y=.485

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.460, X2=.650, Y2=.510
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.460, X2=.662, Y2=.510

FIELD,   AT2,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.422, X2=.700, Y2=.447

# 10dB Directional Coupler and attenuator
LINE,    L8,    X=.650, Y=.485,  X=.741, Y=.485
BOX,     B105,  HIDEREF, X1=.670, Y1=.470, X2=.720, Y2=.500
LINE,    L9,    X=.675, Y=.489, X=.690, Y=.489
LINE,    L10,   X=.690, Y=.489, X=.690, Y=.535
LINE,    L11,   X=.690, Y=.535, X=.450, Y=.535
LINE,    L12,   X=.450, Y=.535, X=.450, Y=.610
LINE,    L13,   X=.450, Y=.610, X=.522, Y=.610

ATTEN1,  ATT101, HIDEREF, X1=.460, Y1=.585, X2=.510, Y2=.635
BOX,     B104,   HIDEREF, X1=.472, Y1=.575, X2=.497, Y2=.645

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.522, Y1=.595, X2=.547, Y2=.625
LINE,    L105, X=.547, Y=.595, X=.547, Y=.625
# end of diode

LINE,    L106, HARROW, X=.547, Y=.610, X=.595, Y=.610
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.580
FIELD,   AP2,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.597, x2=.720, y2=.622

# SP4T Output Selection Switch
SPNTSW,  S4,     NTHROWS=4, X1=.745, Y2=.510, X2=.765, Y1=.460, HIDEREF
TEXT,    TXT26,  TEXT=SW2, X=.755, Y=.525

# Line to Output J3
LINE,    L14,    X=.765,  Y=.460, X=.785, Y=.460
LINE,    L15,    X=.785,  Y=.460, X=.785, Y=.410
LINE,    L16,    HARROW,  X=.785,  Y=.410, X=.915, Y=.410
TEXT,    TXT16,  TEXT=J3, X=.940, Y=.410

# Line and Bandpass Filter to Output J4
LINE,    L17,    X=.765,  Y=.476, X=.800, Y=.476
LINE,    L18,    X=.800,  Y=.476, X=.800, Y=.445
LINE,    L19,    X=.800,  Y=.445, X=.815, Y=.445
BOX,     B104,   HIDEREF, X1=.815, Y1=.465, X2=.890, Y2=.425
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.435
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.453
LINE,    L20,    HARROW,  X=.890,  Y=.445, X=.915, Y=.445
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.445

# Line to Output J9
LINE,    L21,   HARROW,  X=.765, Y=.493, X=.915, Y=.493
TEXT,    TXT18, TEXT=J9, X=.940, Y=.493

# Lines through Low Pass Filter to Power Divider
LINE,    L22,    X=.765, Y=.510, X=.800, Y=.510
LINE,    L23,    X=.800, Y=.510, X=.800, Y=.535
LINE,    L24,    X=.800, Y=.535, X=.815, Y=.535
BOX,     B105,   HIDEREF, X1=.815, Y1=.555, X2=.890, Y2=.515
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.525
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.541
LINE,    L25,    X=.890, Y=.535, X=.897, Y=.535
LINE,    L26,    X=.897, Y=.535, X=.897, Y=.565
LINE,    L27,    X=.897, Y=.565, X=.750, Y=.565
LINE,    L28,    X=.750, Y=.565, X=.750, Y=.630
LINE,    L29,    X=.750, Y=.630, X=.780, Y=.630
BOX,     B106,   HIDEREF, X1=.780, Y1=.603, X2=.835, Y2=.655
PWRDIV,  PD1,    X1=.780, Y1=.610, X2=.825, Y2=.650, HIDEREF

# Line through amplifier to output J5
LINE,    L30,    X=.825, Y=.610, X=.840, Y=.610
LINE,    L31,    X=.840, Y=.610, X=.840, Y=.590
LINE,    L32,    X=.840, Y=.590, X=.870, Y=.590
AMP,     A6,     X1=.870, Y1=.580, X2=.895, Y2=.600, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.590, X=.915, Y=.590
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.590

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.630, X=.810, Y=.620
LINE,    L35,   X=.810, Y=.620, X=.870, Y=.620
AMP,     A5,    X1=.870, Y1=.610, X2=.895, Y2=.630, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.620, X=.915, Y=.620
TEXT,    TXT20, TEXT=J6, X=.940, Y=.620

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.630, X=.810, Y=.640
LINE,    L38,   X=.810, Y=.640, X=.850, Y=.640
LINE,    L39,   X=.850, Y=.640, X=.850, Y=.645
LINE,    L40,   X=.850, Y=.645, X=.870, Y=.645
AMP,     A4,    X1=.870, Y1=.635, X2=.895, Y2=.655, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.645, X=.915, Y=.645
TEXT,    TXT21, TEXT=J7, X=.940, Y=.645

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.650, X=.840, Y=.650
LINE,    L43,   X=.840, Y=.650, X=.840, Y=.670
LINE,    L44,   X=.840, Y=.670, X=.870, Y=.670
AMP,     A3,    X1=.870, Y1=.660, X2=.895, Y2=.680, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.670, X=.915, Y=.670
TEXT,    TXT22, TEXT=J8, X=.940, Y=.670


//*************** converters 2 & 6 *************************//

SCHEMATIC,SCH4, TITLE=CONVERTERS 2 & 6, WIDTH=.976, HEIGHT=.7

# Some voltage monitors
FIELD,   PSP15,FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.015,
						  X2=.550, Y2=.035
FIELD,   PSN15,FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.037,
						  X2=.550, Y2=.057
FIELD,   PSP5, FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.059,
						  X2=.550, Y2=.079

TEXT,    TXT55, TEXT=+15V, X=.420, Y=.025
TEXT,    TXT56, TEXT=-15V, X=.418, Y=.047
TEXT,    TXT57, TEXT=+5V, X=.418, Y=.069

# X21 Multiplier Status Monitor
FIELD,   FAULT,FTYPE=STRING, NCHAR=6, OUTLINED,  X1=.450, Y1=.084,
						 X2=.550, Y2=.104
TEXT,    TXT58, TEXT=X21, X=.420, Y=.094

# Some control Buttons
BUTTON,  B4,   TEXT=Update, OUTLINED, x1=.575, y1=.025, x2=.675, y2=.075

BUTTON,  B5,   TEXT=Poll, TOGGLE, OUTLINED, x1=.690, y1=.025, x2=.810, y2=.075

BUTTON,  B6,   TEXT=Init, OUTLINED, x1=.825, y1=.025, x2=.925, y2=.075

# Converter Selection Boxes
BOX,     B001, X1=.025,  Y1=.025, X2=.175, Y2=.065, HIDEREF, LINK=SCH1
TEXT,    TXT1, TEXT=RETURN TO,    X=.100, Y=.039
TEXT,    TXT2, TEXT=MAIN MENU,    X=.100, Y=.056

BOX,     B002, X1=.025,  Y1=.077, X2=.175, Y2=.117, HIDEREF, LINK=SCH3
TEXT,    TXT3, TEXT=CONVERTERS,  X=.100, Y=.091
TEXT,    TXT4, TEXT=1 AND 5,     X=.100, Y=.108

BOX,     B003, X1=.190,  Y1=.025, X2=.340, Y2=.065, HIDEREF, LINK=SCH5
TEXT,    TXT5, TEXT=CONVERTERS,  X=.265, Y=.039
TEXT,    TXT6, TEXT=3 AND 7,     X=.265, Y=.056

BOX,     B004, X1=.190,  Y1=.077, X2=.340, Y2=.117, HIDEREF, LINK=SCH6
TEXT,    TXT7, TEXT=CONVERTERS,  X=.265, Y=.091
TEXT,    TXT8, TEXT=4 AND 8,     X=.265, Y=.108


//******************* IF CONVERTER 2 ***************************//

# IF Converter Block Diagram (simplified)

TEXT,    TXT10, TEXT=A,  X=.025, Y=.177
TEXT,    TXT11, TEXT=B,  X=.025, Y=.202
TEXT,    TXT24, TEXT=CONVERTER 2, X=.125, Y=.150

# SPDT Input Switch
SPDTSW,  S5,    X1=.050, Y2=.202, X2=.075, Y1=.177, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.220
LINE,    L1,    X=.075,  Y=.190,  X=.100,  Y=.190

# Mixer and line to LO2 Synthesizer #2
MIXER,   MX2,   X=.125,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.190,  X=.175,  Y=.190
LINE,    L48,   X=.125, Y=.215, X=.125, Y=.270
LINE,    L49,   HARROW, X=.125, Y=.270, X=.125, Y=.269
TEXT,    TXT24, TEXT=LO2, X=.125, Y=.290
TEXT,    TXT27, TEXT=SYNTHESIZER 2, X=.125, Y=.305

# LO2 Synthesizer #2 control fields
FIELD,   SC2A,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		MIN=10.0, MAX=18.0, X1=.045, Y1=.315, X2=.180, Y2=.340
TEXT,    TXT30, TEXT=(GHZ), X=.220, Y=.3275

FIELD,   SC2B,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		MIN=-119.9, MAX=15.0, X1=.045, Y1=.350, X2=.180, Y2=.375
TEXT,    TXT31, TEXT=(dBm), X=.220, Y=.3625

# Bandpass Filter
BOX,     B100,  X1=.175, Y1=.165, X2=.300, Y2=.215, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.180
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.200
LINE,    L3,    X=.300,  Y=.190, X=.325, Y=.190

# -5 V Supply
FIELD, SUPPLY_3, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.225, X2=.300, Y2=.245
TEXT, TS1, TEXT=-5V:, X=.195, Y=.235


# Amplifier
AMP,     A1,    X1=.325, Y1=.165, X2=.375, Y2=.215, HIDEREF
LINE,    L4,    X=.375,  Y=.190,  X=.400,  Y=.190

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.190,  X=.475,  Y=.190
LINE,    L46,   X=.425,  Y=.215,  X=.425, Y=.270
LINE,    L47,   HARROW, X=.425, Y=.270, X=.425, Y=.269
TEXT,    TXT23, TEXT=LO3, X=.425, Y=.290

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.165, X2=.525, Y2=.215, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.180
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.200
LINE,    L6,    X=.525,  Y=.190,  X=.550,  Y=.190

# Amplifier
AMP,     A2,    X1=.550, Y1=.165, X2=.600, Y2=.215, HIDEREF
LINE,    L7,    X=.600,  Y=.190,  X=.625,  Y=.190

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.165, X2=.650, Y2=.215
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.165, X2=.662, Y2=.215

FIELD,   AT3,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.127, X2=.700, Y2=.152

# 10dB directional coupler and attenuator
LINE,    L8,    X=.650, Y=.190,  X=.741, Y=.190
BOX,     B105,  HIDEREF, X1=.670, Y1=.175, X2=.720, Y2=.205
LINE,    L9,    X=.675, Y=.194, X=.690, Y=.194
LINE,    L10,   X=.690, Y=.194, X=.690, Y=.240
LINE,    L11,   X=.690, Y=.240, X=.450, Y=.240
LINE,    L12,   X=.450, Y=.240, X=.450, Y=.315
LINE,    L13,   X=.450, Y=.315, X=.527, Y=.315

ATTEN1,  ATT101, HIDEREF, X1=.465, Y1=.290, X2=.515, Y2=.340
BOX,     B104,   HIDEREF, X1=.477, Y1=.280, X2=.502, Y2=.350

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.527, Y1=.300, X2=.552, Y2=.330
LINE,    L105, X=.552, Y=.300, X=.552, Y=.330
# end of diode

LINE,    L106, HARROW, X=.552, Y=.315, X=.595, Y=.315
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.285
FIELD,   AP3,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.302, x2=.720, y2=.327

# SP4T Output Selection Switch
SPNTSW,  S6,     NTHROWS=4, X1=.745, Y2=.215, X2=.765, Y1=.165, HIDEREF
TEXT,    TXT26,  TEXT=SW2, X=.755, Y=.228

# Line to output J3
LINE,    L14,    X=.765,  Y=.165, X=.785, Y=.165
LINE,    L15,    X=.785,  Y=.165, X=.785, Y=.115
LINE,    L16,    HARROW,  X=.785,  Y=.115, X=.915, Y=.115
TEXT,    TXT16,  TEXT=J3, X=.940, Y=.115

# Line through Bandpass Filter to output J4
LINE,    L17,    X=.765,  Y=.181, X=.800, Y=.181
LINE,    L18,    X=.800,  Y=.181, X=.800, Y=.150
LINE,    L19,    X=.800,  Y=.150, X=.815, Y=.150
BOX,     B104,   HIDEREF, X1=.815, Y1=.170, X2=.890, Y2=.130
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.140
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.158
LINE,    L20,    HARROW,  X=.890,  Y=.150, X=.915, Y=.150
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.150

# Line to output J9
LINE,    L21,   HARROW,  X=.765, Y=.198, X=.915, Y=.198
TEXT,    TXT18, TEXT=J9, X=.940, Y=.198

# Line through Low Pass Filter to Power Divider
LINE,    L22,    X=.765, Y=.215, X=.800, Y=.215
LINE,    L23,    X=.800, Y=.215, X=.800, Y=.240
LINE,    L24,    X=.800, Y=.240, X=.815, Y=.240
BOX,     B105,   HIDEREF, X1=.815, Y1=.260, X2=.890, Y2=.220
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.230
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.248
LINE,    L25,    X=.890, Y=.240, X=.897, Y=.240
LINE,    L26,    X=.897, Y=.240, X=.897, Y=.270
LINE,    L27,    X=.897, Y=.270, X=.750, Y=.270
LINE,    L28,    X=.750, Y=.270, X=.750, Y=.335
LINE,    L29,    X=.750, Y=.335, X=.780, Y=.335
BOX,     B106,   HIDEREF, X1=.780, Y1=.308, X2=.835, Y2=.360
PWRDIV,  PD1,    X1=.780, Y1=.315, X2=.825, Y2=.355, HIDEREF

# Line through amplifier to output J5
LINE,    L30,    X=.825, Y=.315, X=.840, Y=.315
LINE,    L31,    X=.840, Y=.315, X=.840, Y=.295
LINE,    L32,    X=.840, Y=.295, X=.870, Y=.295
AMP,     A6,     X1=.870, Y1=.285, X2=.895, Y2=.305, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.295, X=.915, Y=.295
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.295

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.335, X=.810, Y=.325
LINE,    L35,   X=.810, Y=.325, X=.870, Y=.325
AMP,     A5,    X1=.870, Y1=.315, X2=.895, Y2=.335, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.325, X=.915, Y=.325
TEXT,    TXT20, TEXT=J6, X=.940, Y=.325

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.335, X=.810, Y=.345
LINE,    L38,   X=.810, Y=.345, X=.850, Y=.345
LINE,    L39,   X=.850, Y=.345, X=.850, Y=.350
LINE,    L40,   X=.850, Y=.350, X=.870, Y=.350
AMP,     A4,    X1=.870, Y1=.340, X2=.895, Y2=.360, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.350, X=.915, Y=.350
TEXT,    TXT21, TEXT=J7, X=.940, Y=.350

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.355, X=.840, Y=.355
LINE,    L43,   X=.840, Y=.355, X=.840, Y=.375
LINE,    L44,   X=.840, Y=.375, X=.870, Y=.375
AMP,     A3,    X1=.870, Y1=.365, X2=.895, Y2=.385, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.375, X=.915, Y=.375
TEXT,    TXT22, TEXT=J8, X=.940, Y=.375


//**************** IF CONVERTER #6 *****************//

TEXT,    TXT10, TEXT=A,  X=.025, Y=.472
TEXT,    TXT11, TEXT=B,  X=.025, Y=.497
TEXT,    TXT24, TEXT=CONVERTER 6, X=.125, Y=.445

# SPDT Input Switch
SPDTSW,  S7,    X1=.050, Y2=.497, X2=.075, Y1=.472, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.515
LINE,    L1,    X=.075,  Y=.485,  X=.100,  Y=.485

# Mixer and Line to LO2 Synthesizer #2
MIXER,   MX2,   X=.125,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.485,  X=.175,  Y=.485
LINE,    L46,   X=.125,  Y=.510,  X=.125, Y=.565
LINE,    L47,   HARROW, X=.125, Y=.565, X=.125, Y=.564
TEXT,    TXT23, TEXT=LO2, X=.125, Y=.584
TEXT,    TXT27, TEXT=SYNTHESIZER 2, X=.125, Y=.599

# Bandpass Filter
BOX,     B100,  X1=.175, Y1=.460, X2=.300, Y2=.510, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.475
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.495
LINE,    L3,    X=.300,  Y=.485, X=.325, Y=.485

# -5 V Supply
FIELD, SUPPLY_4, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.525, X2=.300, Y2=.545
TEXT, TS1, TEXT=-5V:, X=.195, Y=.535

# Amplifier
AMP,     A1,    X1=.325, Y1=.460, X2=.375, Y2=.510, HIDEREF
LINE,    L4,    X=.375,  Y=.485,  X=.400,  Y=.485

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.485,  X=.475,  Y=.485
LINE,    L48,   X=.425,  Y=.510,  X=.425, Y=.565
LINE,    L49,   HARROW, X=.425, Y=.565, X=.425, Y=.564
TEXT,    TXT24, TEXT=LO3, X=.425, Y=.585

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.460, X2=.525, Y2=.510, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.475
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.495
LINE,    L6,    X=.525,  Y=.485,  X=.550,  Y=.485

# Amplifier
AMP,     A2,    X1=.550, Y1=.460, X2=.600, Y2=.510, HIDEREF
LINE,    L7,    X=.600,  Y=.485,  X=.625,  Y=.485

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.460, X2=.650, Y2=.510
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.460, X2=.662, Y2=.510

FIELD,   AT4,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.422, X2=.700, Y2=.447

# 10dB directional coupler and attenuator
LINE,    L8,    X=.650, Y=.485,  X=.741, Y=.485
BOX,     B105,  HIDEREF, X1=.670, Y1=.470, X2=.720, Y2=.500
LINE,    L9,    X=.675, Y=.489, X=.690, Y=.489
LINE,    L10,   X=.690, Y=.489, X=.690, Y=.535
LINE,    L11,   X=.690, Y=.535, X=.450, Y=.535
LINE,    L12,   X=.450, Y=.535, X=.450, Y=.610
LINE,    L13,   X=.450, Y=.610, X=.522, Y=.610

ATTEN1,  ATT101, HIDEREF, X1=.460, Y1=.585, X2=.510, Y2=.635
BOX,     B104,   HIDEREF, X1=.472, Y1=.575, X2=.497, Y2=.645

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.522, Y1=.595, X2=.547, Y2=.625
LINE,    L105, X=.547, Y=.595, X=.547, Y=.625
# end of diode

LINE,    L106, HARROW, X=.547, Y=.610, X=.595, Y=.610
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.580
FIELD,   AP4,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.597, x2=.720, y2=.622

# SP4T Output Selection Switch
SPNTSW,  S8,    NTHROWS=4, X1=.745, Y2=.510, X2=.765, Y1=.460, HIDEREF
TEXT,    TXT26, TEXT=SW2, X=.755, Y=.525

# Line to output J3
LINE,    L14,   X=.765,  Y=.460, X=.785, Y=.460
LINE,    L15,   X=.785,  Y=.460, X=.785, Y=.410
LINE,    L16,   HARROW,  X=.785,  Y=.410, X=.915, Y=.410
TEXT,    TXT16, TEXT=J3, X=.940, Y=.410

# Line through Bandpass Filter to output J4
LINE,    L17,    X=.765,  Y=.476, X=.800, Y=.476
LINE,    L18,    X=.800,  Y=.476, X=.800, Y=.445
LINE,    L19,    X=.800,  Y=.445, X=.815, Y=.445
BOX,     B104,   HIDEREF, X1=.815, Y1=.465, X2=.890, Y2=.425
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.435
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.453
LINE,    L20,    HARROW,  X=.890,  Y=.445, X=.915, Y=.445
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.445

# Line to output J9
LINE,    L21,   HARROW,  X=.765, Y=.493, X=.915, Y=.493
TEXT,    TXT18, TEXT=J9, X=.940, Y=.493

# Line through Low Pass filter to Power Divider
LINE,    L22,    X=.765, Y=.510, X=.800, Y=.510
LINE,    L23,    X=.800, Y=.510, X=.800, Y=.535
LINE,    L24,    X=.800, Y=.535, X=.815, Y=.535
BOX,     B105,   HIDEREF, X1=.815, Y1=.555, X2=.890, Y2=.515
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.525
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.541
LINE,    L25,    X=.890, Y=.535, X=.897, Y=.535
LINE,    L26,    X=.897, Y=.535, X=.897, Y=.565
LINE,    L27,    X=.897, Y=.565, X=.750, Y=.565
LINE,    L28,    X=.750, Y=.565, X=.750, Y=.630
LINE,    L29,    X=.750, Y=.630, X=.780, Y=.630
BOX,     B106,   HIDEREF, X1=.780, Y1=.603, X2=.835, Y2=.655
PWRDIV,  PD1,    X1=.780, Y1=.610, X2=.825, Y2=.650, HIDEREF

# Line through amplifier to output J5
LINE,    L30,    X=.825, Y=.610, X=.840, Y=.610
LINE,    L31,    X=.840, Y=.610, X=.840, Y=.590
LINE,    L32,    X=.840, Y=.590, X=.870, Y=.590
AMP,     A6,     X1=.870, Y1=.580, X2=.895, Y2=.600, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.590, X=.915, Y=.590
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.590

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.630, X=.810, Y=.620
LINE,    L35,   X=.810, Y=.620, X=.870, Y=.620
AMP,     A5,    X1=.870, Y1=.610, X2=.895, Y2=.630, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.620, X=.915, Y=.620
TEXT,    TXT20, TEXT=J6, X=.940, Y=.620

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.630, X=.810, Y=.640
LINE,    L38,   X=.810, Y=.640, X=.850, Y=.640
LINE,    L39,   X=.850, Y=.640, X=.850, Y=.645
LINE,    L40,   X=.850, Y=.645, X=.870, Y=.645
AMP,     A4,    X1=.870, Y1=.635, X2=.895, Y2=.655, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.645, X=.915, Y=.645
TEXT,    TXT21, TEXT=J7, X=.940, Y=.645

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.650, X=.840, Y=.650
LINE,    L43,   X=.840, Y=.650, X=.840, Y=.670
LINE,    L44,   X=.840, Y=.670, X=.870, Y=.670
AMP,     A3,    X1=.870, Y1=.660, X2=.895, Y2=.680, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.670, X=.915, Y=.670
TEXT,    TXT22, TEXT=J8, X=.940, Y=.670


//***************** CONVERTERS 3 & 7 ***************************//

SCHEMATIC,SCH5, TITLE=CONVERTERS 3 & 7, WIDTH=.976, HEIGHT=.7


# Some voltage monitors
FIELD,   PSP15,FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.015,
						  X2=.550, Y2=.035
FIELD,   PSN15,FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.037,
						  X2=.550, Y2=.057
FIELD,   PSP5, FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.059,
						  X2=.550, Y2=.079
TEXT,    TXT55, TEXT=+15V, X=.420, Y=.025
TEXT,    TXT56, TEXT=-15V, X=.418, Y=.047
TEXT,    TXT57, TEXT=+5V, X=.418, Y=.069

# X21 Multiplier Status Monitor
FIELD,   FAULT,FTYPE=STRING, NCHAR=6, OUTLINED,  X1=.450, Y1=.084,
						 X2=.550, Y2=.104
TEXT,    TXT58, TEXT=X21, X=.420, Y=.094

# Some control Buttons
BUTTON,  B7,   TEXT=Update, OUTLINED, x1=.575, y1=.025, x2=.675, y2=.075

BUTTON,  B8,   TEXT=Poll, TOGGLE, OUTLINED, x1=.690, y1=.025, x2=.810, y2=.075

BUTTON,  B9,   TEXT=Init, OUTLINED, x1=.825, y1=.025, x2=.925, y2=.075

# Converter selection boxes
BOX,     B001, X1=.025,  Y1=.025, X2=.175, Y2=.065, HIDEREF, LINK=SCH1
TEXT,    TXT1, TEXT=RETURN TO,    X=.100, Y=.039
TEXT,    TXT2, TEXT=MAIN MENU,    X=.100, Y=.056

BOX,     B002, X1=.025,  Y1=.077, X2=.175, Y2=.117, HIDEREF, LINK=SCH3
TEXT,    TXT3, TEXT=CONVERTERS,  X=.100, Y=.091
TEXT,    TXT4, TEXT=1 AND 5,     X=.100, Y=.108

BOX,     B003, X1=.190,  Y1=.025, X2=.340, Y2=.065, HIDEREF, LINK=SCH4
TEXT,    TXT5, TEXT=CONVERTERS,  X=.265, Y=.039
TEXT,    TXT6, TEXT=2 AND 6,     X=.265, Y=.056

BOX,     B004, X1=.190,  Y1=.077, X2=.340, Y2=.117, HIDEREF, LINK=SCH6
TEXT,    TXT7, TEXT=CONVERTERS,  X=.265, Y=.091
TEXT,    TXT8, TEXT=4 AND 8,     X=.265, Y=.108

//*********************** IF CONVERTER 3 *************************//

# IF Converter Block Diagram (simplified)

TEXT,    TXT10, TEXT=A,  X=.025, Y=.177
TEXT,    TXT11, TEXT=B,  X=.025, Y=.202
TEXT,    TXT24, TEXT=CONVERTER 3, X=.125, Y=.150

# SPDT Input Switch
SPDTSW,  S9,    X1=.050, Y2=.202, X2=.075, Y1=.177, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.220
LINE,    L1,    X=.075,  Y=.190,  X=.100,  Y=.190

# Mixer and line to LO2 Synthesizer #3
MIXER,   MX2,   X=.125,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.190,  X=.175,  Y=.190
LINE,    L48,   X=.125, Y=.215, X=.125, Y=.270
LINE,    L49,   HARROW, X=.125, Y=.270, X=.125, Y=.269
TEXT,    TXT24, TEXT=LO2, X=.125, Y=.290
TEXT,    TXT27, TEXT=SYNTHESIZER 3, X=.125, Y=.305

# Control Fields for LO2 Synthesizer #3
FIELD,   SC3A,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		MIN=10.0, MAX=18.0, X1=.045, Y1=.315, X2=.180, Y2=.340
TEXT,    TXT30, TEXT=(GHZ), X=.220, Y=.3275

FIELD,   SC3B,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		MIN=-119.9, MAX=15.0, X1=.045, Y1=.350, X2=.180, Y2=.375
TEXT,    TXT31, TEXT=(dBm), X=.220, Y=.3625

# Bandpass Filter
BOX,     B100,  X1=.175, Y1=.165, X2=.300, Y2=.215, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.180
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.200
LINE,    L3,    X=.300,  Y=.190, X=.325, Y=.190

# -5 V Supply
FIELD, SUPPLY_5, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.225, X2=.300, Y2=.245
TEXT, TS1, TEXT=-5V:, X=.195, Y=.235

# Amplifier
AMP,     A1,    X1=.325, Y1=.165, X2=.375, Y2=.215, HIDEREF
LINE,    L4,    X=.375,  Y=.190,  X=.400,  Y=.190

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.190,  X=.475,  Y=.190
LINE,    L46,   X=.425,  Y=.215,  X=.425, Y=.270
LINE,    L47,   HARROW, X=.425, Y=.270, X=.425, Y=.269
TEXT,    TXT23, TEXT=LO3, X=.425, Y=.290

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.165, X2=.525, Y2=.215, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.180
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.200
LINE,    L6,    X=.525,  Y=.190,  X=.550,  Y=.190

# Amplifier
AMP,     A2,    X1=.550, Y1=.165, X2=.600, Y2=.215, HIDEREF
LINE,    L7,    X=.600,  Y=.190,  X=.625,  Y=.190

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.165, X2=.650, Y2=.215
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.165, X2=.662, Y2=.215

FIELD,   AT5,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.127, X2=.700, Y2=.152

# 10dB directional coupler and attenuator
LINE,    L8,    X=.650, Y=.190,  X=.741, Y=.190
BOX,     B105,  HIDEREF, X1=.670, Y1=.175, X2=.720, Y2=.205
LINE,    L9,    X=.675, Y=.194, X=.690, Y=.194
LINE,    L10,   X=.690, Y=.194, X=.690, Y=.240
LINE,    L11,   X=.690, Y=.240, X=.450, Y=.240
LINE,    L12,   X=.450, Y=.240, X=.450, Y=.315
LINE,    L13,   X=.450, Y=.315, X=.527, Y=.315

ATTEN1,  ATT101, HIDEREF, X1=.465, Y1=.290, X2=.515, Y2=.340
BOX,     B104,   HIDEREF, X1=.477, Y1=.280, X2=.502, Y2=.350

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.527, Y1=.300, X2=.552, Y2=.330
LINE,    L105, X=.552, Y=.300, X=.552, Y=.330
# end of diode

LINE,    L106, HARROW, X=.552, Y=.315, X=.595, Y=.315
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.285
FIELD,   AP5,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.302, x2=.720, y2=.327

# SP4T Output Selection Switch
SPNTSW,  S10,    NTHROWS=4, X1=.745, Y2=.215, X2=.765, Y1=.165, HIDEREF
TEXT,    TXT26,  TEXT=SW2, X=.755, Y=.228

# Line to output J3
LINE,    L14,    X=.765,  Y=.165, X=.785, Y=.165
LINE,    L15,    X=.785,  Y=.165, X=.785, Y=.115
LINE,    L16,    HARROW,  X=.785,  Y=.115, X=.915, Y=.115
TEXT,    TXT16,  TEXT=J3, X=.940, Y=.115

# Line through Bandpass Filter to output J4
LINE,    L17,    X=.765,  Y=.181, X=.800, Y=.181
LINE,    L18,    X=.800,  Y=.181, X=.800, Y=.150
LINE,    L19,    X=.800,  Y=.150, X=.815, Y=.150
BOX,     B104,   HIDEREF, X1=.815, Y1=.170, X2=.890, Y2=.130
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.140
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.158
LINE,    L20,    HARROW,  X=.890,  Y=.150, X=.915, Y=.150
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.150

# Line to output J9
LINE,    L21,   HARROW,  X=.765, Y=.198, X=.915, Y=.198
TEXT,    TXT18, TEXT=J9, X=.940, Y=.198

# Line through Low Pass Filter to Power Divider
LINE,    L22,    X=.765, Y=.215, X=.800, Y=.215
LINE,    L23,    X=.800, Y=.215, X=.800, Y=.240
LINE,    L24,    X=.800, Y=.240, X=.815, Y=.240
BOX,     B105,   HIDEREF, X1=.815, Y1=.260, X2=.890, Y2=.220
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.230
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.248
LINE,    L25,    X=.890, Y=.240, X=.897, Y=.240
LINE,    L26,    X=.897, Y=.240, X=.897, Y=.270
LINE,    L27,    X=.897, Y=.270, X=.750, Y=.270
LINE,    L28,    X=.750, Y=.270, X=.750, Y=.335
LINE,    L29,    X=.750, Y=.335, X=.780, Y=.335
BOX,     B106,   HIDEREF, X1=.780, Y1=.308, X2=.835, Y2=.360
PWRDIV,  PD1,    X1=.780, Y1=.315, X2=.825, Y2=.355, HIDEREF

# Line through amplifier to output J5
LINE,    L30,    X=.825, Y=.315, X=.840, Y=.315
LINE,    L31,    X=.840, Y=.315, X=.840, Y=.295
LINE,    L32,    X=.840, Y=.295, X=.870, Y=.295
AMP,     A6,     X1=.870, Y1=.285, X2=.895, Y2=.305, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.295, X=.915, Y=.295
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.295

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.335, X=.810, Y=.325
LINE,    L35,   X=.810, Y=.325, X=.870, Y=.325
AMP,     A5,    X1=.870, Y1=.315, X2=.895, Y2=.335, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.325, X=.915, Y=.325
TEXT,    TXT20, TEXT=J6, X=.940, Y=.325

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.335, X=.810, Y=.345
LINE,    L38,   X=.810, Y=.345, X=.850, Y=.345
LINE,    L39,   X=.850, Y=.345, X=.850, Y=.350
LINE,    L40,   X=.850, Y=.350, X=.870, Y=.350
AMP,     A4,    X1=.870, Y1=.340, X2=.895, Y2=.360, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.350, X=.915, Y=.350
TEXT,    TXT21, TEXT=J7, X=.940, Y=.350

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.355, X=.840, Y=.355
LINE,    L43,   X=.840, Y=.355, X=.840, Y=.375
LINE,    L44,   X=.840, Y=.375, X=.870, Y=.375
AMP,     A3,    X1=.870, Y1=.365, X2=.895, Y2=.385, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.375, X=.915, Y=.375
TEXT,    TXT22, TEXT=J8, X=.940, Y=.375


//**************** IF CONVERTER #7 *****************//

TEXT,    TXT10, TEXT=A,  X=.025, Y=.472
TEXT,    TXT11, TEXT=B,  X=.025, Y=.497
TEXT,    TXT24, TEXT=CONVERTER 7, X=.125, Y=.445

# SPDT Input Switch
SPDTSW,  S11,   X1=.050, Y2=.497, X2=.075, Y1=.472, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.515
LINE,    L1,    X=.075,  Y=.485,  X=.100,  Y=.485

# Mixer and line to LO2 Synthesizer #3
MIXER,   MX2,   X=.125,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.485,  X=.175,  Y=.485
LINE,    L46,   X=.125,  Y=.510,  X=.125, Y=.565
LINE,    L47,   HARROW, X=.125, Y=.565, X=.125, Y=.564
TEXT,    TXT23, TEXT=LO2, X=.125, Y=.584
TEXT,    TXT28, TEXT=SYNTHESIZER 3, X=.125, Y=.599

# Bandpass filter
BOX,     B100,  X1=.175, Y1=.460, X2=.300, Y2=.510, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.475
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.495
LINE,    L3,    X=.300,  Y=.485, X=.325, Y=.485

# -5 V Supply
FIELD, SUPPLY_6, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.525, X2=.300, Y2=.545
TEXT, TS1, TEXT=-5V:, X=.195, Y=.535

# Amplifier
AMP,     A1,    X1=.325, Y1=.460, X2=.375, Y2=.510, HIDEREF
LINE,    L4,    X=.375,  Y=.485,  X=.400,  Y=.485

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.485,  X=.475,  Y=.485
LINE,    L48,   X=.425,  Y=.510,  X=.425, Y=.565
LINE,    L49,   HARROW, X=.425, Y=.565, X=.425, Y=.564
TEXT,    TXT24, TEXT=LO3, X=.425, Y=.585

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.460, X2=.525, Y2=.510, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.475
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.495
LINE,    L6,    X=.525,  Y=.485,  X=.550,  Y=.485

# Amplifier
AMP,     A2,    X1=.550, Y1=.460, X2=.600, Y2=.510, HIDEREF
LINE,    L7,    X=.600,  Y=.485,  X=.625,  Y=.485

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.460, X2=.650, Y2=.510
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.460, X2=.662, Y2=.510

FIELD,   AT6,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.422, X2=.700, Y2=.447

# 10dB directional coupler and attenuator
LINE,    L8,    X=.650, Y=.485,  X=.741, Y=.485
BOX,     B105,  HIDEREF, X1=.670, Y1=.470, X2=.720, Y2=.500
LINE,    L9,    X=.675, Y=.489, X=.690, Y=.489
LINE,    L10,   X=.690, Y=.489, X=.690, Y=.535
LINE,    L11,   X=.690, Y=.535, X=.450, Y=.535
LINE,    L12,   X=.450, Y=.535, X=.450, Y=.610
LINE,    L13,   X=.450, Y=.610, X=.522, Y=.610

ATTEN1,  ATT101, HIDEREF, X1=.460, Y1=.585, X2=.510, Y2=.635
BOX,     B104,   HIDEREF, X1=.472, Y1=.575, X2=.497, Y2=.645

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.522, Y1=.595, X2=.547, Y2=.625
LINE,    L105, X=.547, Y=.595, X=.547, Y=.625
# end of diode

LINE,    L106, HARROW, X=.547, Y=.610, X=.595, Y=.610
# Front Panel meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.580
FIELD,   AP6,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.597, x2=.720, y2=.622

# SP4T Output Selection Switch
SPNTSW,  S12,    NTHROWS=4, X1=.745, Y2=.510, X2=.765, Y1=.460, HIDEREF
TEXT,    TXT26,  TEXT=SW2, X=.755, Y=.525

# Line to output J3
LINE,    L14,    X=.765,  Y=.460, X=.785, Y=.460
LINE,    L15,    X=.785,  Y=.460, X=.785, Y=.410
LINE,    L16,    HARROW,  X=.785,  Y=.410, X=.915, Y=.410
TEXT,    TXT16,  TEXT=J3, X=.940, Y=.410

# Line through Bandpass filter to output J4
LINE,    L17,    X=.765,  Y=.476, X=.800, Y=.476
LINE,    L18,    X=.800,  Y=.476, X=.800, Y=.445
LINE,    L19,    X=.800,  Y=.445, X=.815, Y=.445
BOX,     B104,   HIDEREF, X1=.815, Y1=.465, X2=.890, Y2=.425
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.435
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.453
LINE,    L20,    HARROW,  X=.890,  Y=.445, X=.915, Y=.445
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.445

# Line to output J9
LINE,    L21,   HARROW,  X=.765, Y=.493, X=.915, Y=.493
TEXT,    TXT18, TEXT=J9, X=.940, Y=.493

# Line through Low Pass Filter to Power Divider
LINE,    L22,    X=.765, Y=.510, X=.800, Y=.510
LINE,    L23,    X=.800, Y=.510, X=.800, Y=.535
LINE,    L24,    X=.800, Y=.535, X=.815, Y=.535
BOX,     B105,   HIDEREF, X1=.815, Y1=.555, X2=.890, Y2=.515
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.525
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.541
LINE,    L25,    X=.890, Y=.535, X=.897, Y=.535
LINE,    L26,    X=.897, Y=.535, X=.897, Y=.565
LINE,    L27,    X=.897, Y=.565, X=.750, Y=.565
LINE,    L28,    X=.750, Y=.565, X=.750, Y=.630
LINE,    L29,    X=.750, Y=.630, X=.780, Y=.630
BOX,     B106,   HIDEREF, X1=.780, Y1=.603, X2=.835, Y2=.655
PWRDIV,  PD1,    X1=.780, Y1=.610, X2=.825, Y2=.650, HIDEREF

# Line through amplifier to outpu J5
LINE,    L30,    X=.825, Y=.610, X=.840, Y=.610
LINE,    L31,    X=.840, Y=.610, X=.840, Y=.590
LINE,    L32,    X=.840, Y=.590, X=.870, Y=.590
AMP,     A6,     X1=.870, Y1=.580, X2=.895, Y2=.600, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.590, X=.915, Y=.590
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.590

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.630, X=.810, Y=.620
LINE,    L35,   X=.810, Y=.620, X=.870, Y=.620
AMP,     A5,    X1=.870, Y1=.610, X2=.895, Y2=.630, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.620, X=.915, Y=.620
TEXT,    TXT20, TEXT=J6, X=.940, Y=.620

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.630, X=.810, Y=.640
LINE,    L38,   X=.810, Y=.640, X=.850, Y=.640
LINE,    L39,   X=.850, Y=.640, X=.850, Y=.645
LINE,    L40,   X=.850, Y=.645, X=.870, Y=.645
AMP,     A4,    X1=.870, Y1=.635, X2=.895, Y2=.655, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.645, X=.915, Y=.645
TEXT,    TXT21, TEXT=J7, X=.940, Y=.645

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.650, X=.840, Y=.650
LINE,    L43,   X=.840, Y=.650, X=.840, Y=.670
LINE,    L44,   X=.840, Y=.670, X=.870, Y=.670
AMP,     A3,    X1=.870, Y1=.660, X2=.895, Y2=.680, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.670, X=.915, Y=.670
TEXT,    TXT22, TEXT=J8, X=.940, Y=.670


//***************** CONVERTERS 4 & 8 **************************//

SCHEMATIC,SCH6, TITLE=CONVERTERS 4 & 8, WIDTH=.976, HEIGHT=.7


# Some voltage monitors
FIELD,   PSP15,FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.015,
						  X2=.550, Y2=.035
FIELD,   PSN15,FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.037,
						  X2=.550, Y2=.057
FIELD,   PSP5, FTYPE=REAL, NCHAR=6, OUTLINED, X1=.450, Y1=.059,
						  X2=.550, Y2=.079

TEXT,    TXT55, TEXT=+15V, X=.420, Y=.025
TEXT,    TXT56, TEXT=-15V, X=.418, Y=.047
TEXT,    TXT57, TEXT=+5V, X=.418, Y=.069

# X21 Multiplier Status Monitor
FIELD,   FAULT,FTYPE=STRING, NCHAR=6, OUTLINED,  X1=.450, Y1=.084,
						 X2=.550, Y2=.104
TEXT,    TXT58, TEXT=X21, X=.420, Y=.094

# Some control Buttons
BUTTON,  B10,   TEXT=Update, OUTLINED, x1=.575, y1=.025, x2=.675, y2=.075

BUTTON,  B11,   TEXT=Poll, TOGGLE, OUTLINED, x1=.690, y1=.025, x2=.810, y2=.075

BUTTON,  B12,   TEXT=Init, OUTLINED, x1=.825, y1=.025, x2=.925, y2=.075

# Converter Selection boxes
BOX,     B001, X1=.025,  Y1=.025, X2=.175, Y2=.065, HIDEREF, LINK=SCH1
TEXT,    TXT1, TEXT=RETURN TO,    X=.100, Y=.039
TEXT,    TXT2, TEXT=MAIN MENU,    X=.100, Y=.056

BOX,     B002, X1=.025,  Y1=.077, X2=.175, Y2=.117, HIDEREF, LINK=SCH3
TEXT,    TXT3, TEXT=CONVERTERS,  X=.100, Y=.091
TEXT,    TXT4, TEXT=1 AND 5,     X=.100, Y=.108

BOX,     B003, X1=.190,  Y1=.025, X2=.340, Y2=.065, HIDEREF, LINK=SCH4
TEXT,    TXT5, TEXT=CONVERTERS,  X=.265, Y=.039
TEXT,    TXT6, TEXT=2 AND 6,     X=.265, Y=.056

BOX,     B004, X1=.190,  Y1=.077, X2=.340, Y2=.117, HIDEREF, LINK=SCH5
TEXT,    TXT7, TEXT=CONVERTERS,  X=.265, Y=.091
TEXT,    TXT8, TEXT=3 AND 7,     X=.265, Y=.108

//**************************** IF CONVERTER 4 *********************//

# IF Converter Block Diagram (simplified)

TEXT,    TXT10, TEXT=A,  X=.025, Y=.177
TEXT,    TXT11, TEXT=B,  X=.025, Y=.202
TEXT,    TXT24, TEXT=CONVERTER 4, X=.125, Y=.150

# SPDT Input Switch
SPDTSW,  S13,   X1=.050, Y2=.202, X2=.075, Y1=.177, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.220
LINE,    L1,    X=.075,  Y=.190,  X=.100,  Y=.190

# Mixer and line to LO2 Synthesizer #4
MIXER,   MX2,   X=.125,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.190,  X=.175,  Y=.190
LINE,    L48,   X=.125, Y=.215, X=.125, Y=.270
LINE,    L49,   HARROW, X=.125, Y=.270, X=.125, Y=.269
TEXT,    TXT24, TEXT=LO2, X=.125, Y=.290
TEXT,    TXT28, TEXT=SYNTHESIZER 4, X=.125, Y=.305

# LO2 Synthesizer #4 Control field
FIELD,   SC4A,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		MIN=10.0, MAX=18.0, X1=.045, Y1=.315, X2=.180, Y2=.340
TEXT,    TXT30, TEXT=(GHZ), X=.220, Y=.3275

FIELD,   SC4B,  FTYPE=REAL, NCHAR=9, OUTLINED, 3D, EDITABLE, INVERTIBLE,
		MIN=-119.9, MAX=15.0, X1=.045, Y1=.350, X2=.180, Y2=.375
TEXT,    TXT31, TEXT=(dBm), X=.220, Y=.3625

# Bandpass filter
BOX,     B100,  X1=.175, Y1=.165, X2=.300, Y2=.215, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.180
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.200
LINE,    L3,    X=.300,  Y=.190, X=.325, Y=.190

# -5 V Supply
FIELD, SUPPLY_7, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.225, X2=.300, Y2=.245
TEXT, TS1, TEXT=-5V:, X=.195, Y=.235

# Amplifier
AMP,     A1,    X1=.325, Y1=.165, X2=.375, Y2=.215, HIDEREF
LINE,    L4,    X=.375,  Y=.190,  X=.400,  Y=.190

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.190,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.190,  X=.475,  Y=.190
LINE,    L46,   X=.425,  Y=.215,  X=.425, Y=.270
LINE,    L47,   HARROW, X=.425, Y=.270, X=.425, Y=.269
TEXT,    TXT23, TEXT=LO3, X=.425, Y=.290

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.165, X2=.525, Y2=.215, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.180
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.200
LINE,    L6,    X=.525,  Y=.190,  X=.550,  Y=.190

# Amplifier
AMP,     A2,    X1=.550, Y1=.165, X2=.600, Y2=.215, HIDEREF
LINE,    L7,    X=.600,  Y=.190,  X=.625,  Y=.190

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.165, X2=.650, Y2=.215
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.165, X2=.662, Y2=.215

FIELD,   AT7,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.127, X2=.700, Y2=.152

# 10dB directional coupler and attenuator
LINE,    L8,    X=.650, Y=.190,  X=.741, Y=.190
BOX,     B105,  HIDEREF, X1=.670, Y1=.175, X2=.720, Y2=.205
LINE,    L9,    X=.675, Y=.194, X=.690, Y=.194
LINE,    L10,   X=.690, Y=.194, X=.690, Y=.240
LINE,    L11,   X=.690, Y=.240, X=.450, Y=.240
LINE,    L12,   X=.450, Y=.240, X=.450, Y=.315
LINE,    L13,   X=.450, Y=.315, X=.527, Y=.315

ATTEN1,  ATT101, HIDEREF, X1=.465, Y1=.290, X2=.515, Y2=.340
BOX,     B104,   HIDEREF, X1=.477, Y1=.280, X2=.502, Y2=.350

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.527, Y1=.300, X2=.552, Y2=.330
LINE,    L105, X=.552, Y=.300, X=.552, Y=.330
# end of diode

LINE,    L106, HARROW, X=.552, Y=.315, X=.595, Y=.315
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.285
FIELD,   AP7,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.302, x2=.720, y2=.327

# SP4T Output Selection Switch
SPNTSW,  S14,    NTHROWS=4, X1=.745, Y2=.215, X2=.765, Y1=.165, HIDEREF
TEXT,    TXT26,  TEXT=SW2, X=.755, Y=.228

# Line to output J3
LINE,    L14,    X=.765,  Y=.165, X=.785, Y=.165
LINE,    L15,    X=.785,  Y=.165, X=.785, Y=.115
LINE,    L16,    HARROW,  X=.785,  Y=.115, X=.915, Y=.115
TEXT,    TXT16,  TEXT=J3, X=.940, Y=.115

# Line through Bandpass filter to output J4
LINE,    L17,    X=.765,  Y=.181, X=.800, Y=.181
LINE,    L18,    X=.800,  Y=.181, X=.800, Y=.150
LINE,    L19,    X=.800,  Y=.150, X=.815, Y=.150
BOX,     B104,   HIDEREF, X1=.815, Y1=.170, X2=.890, Y2=.130
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.140
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.158
LINE,    L20,    HARROW,  X=.890,  Y=.150, X=.915, Y=.150
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.150

# Line to output J9
LINE,    L21,   HARROW,  X=.765, Y=.198, X=.915, Y=.198
TEXT,    TXT18, TEXT=J9, X=.940, Y=.198

# Line through Low Pass Filter to Power Divider
LINE,    L22,    X=.765, Y=.215, X=.800, Y=.215
LINE,    L23,    X=.800, Y=.215, X=.800, Y=.240
LINE,    L24,    X=.800, Y=.240, X=.815, Y=.240
BOX,     B105,   HIDEREF, X1=.815, Y1=.260, X2=.890, Y2=.220
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.230
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.248
LINE,    L25,    X=.890, Y=.240, X=.897, Y=.240
LINE,    L26,    X=.897, Y=.240, X=.897, Y=.270
LINE,    L27,    X=.897, Y=.270, X=.750, Y=.270
LINE,    L28,    X=.750, Y=.270, X=.750, Y=.335
LINE,    L29,    X=.750, Y=.335, X=.780, Y=.335
BOX,     B106,   HIDEREF, X1=.780, Y1=.308, X2=.835, Y2=.360
PWRDIV,  PD1,    X1=.780, Y1=.315, X2=.825, Y2=.355, HIDEREF

# Line through amplifier to output J5
LINE,    L30,    X=.825, Y=.315, X=.840, Y=.315
LINE,    L31,    X=.840, Y=.315, X=.840, Y=.295
LINE,    L32,    X=.840, Y=.295, X=.870, Y=.295
AMP,     A6,     X1=.870, Y1=.285, X2=.895, Y2=.305, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.295, X=.915, Y=.295
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.295

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.335, X=.810, Y=.325
LINE,    L35,   X=.810, Y=.325, X=.870, Y=.325
AMP,     A5,    X1=.870, Y1=.315, X2=.895, Y2=.335, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.325, X=.915, Y=.325
TEXT,    TXT20, TEXT=J6, X=.940, Y=.325

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.335, X=.810, Y=.345
LINE,    L38,   X=.810, Y=.345, X=.850, Y=.345
LINE,    L39,   X=.850, Y=.345, X=.850, Y=.350
LINE,    L40,   X=.850, Y=.350, X=.870, Y=.350
AMP,     A4,    X1=.870, Y1=.340, X2=.895, Y2=.360, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.350, X=.915, Y=.350
TEXT,    TXT21, TEXT=J7, X=.940, Y=.350

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.355, X=.840, Y=.355
LINE,    L43,   X=.840, Y=.355, X=.840, Y=.375
LINE,    L44,   X=.840, Y=.375, X=.870, Y=.375
AMP,     A3,    X1=.870, Y1=.365, X2=.895, Y2=.385, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.375, X=.915, Y=.375
TEXT,    TXT22, TEXT=J8, X=.940, Y=.375



//**************** IF CONVERTER #8 *****************//

TEXT,    TXT10, TEXT=A,  X=.025, Y=.472
TEXT,    TXT11, TEXT=B,  X=.025, Y=.497
TEXT,    TXT24, TEXT=CONVERTER 8, X=.125, Y=.445

# SPDT Input Switch
SPDTSW,  S15,   X1=.050, Y2=.497, X2=.075, Y1=.472, ROT=180, HIDEREF
TEXT,    TXT25, TEXT=SW1, X=.0625, Y=.515
LINE,    L1,    X=.075,  Y=.485,  X=.100,  Y=.485

# Mixer and line to LO2 Synthesizer #4
MIXER,   MX2,   X=.125,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L2,    X=.150,  Y=.485,  X=.175,  Y=.485
LINE,    L46,   X=.125,  Y=.510,  X=.125, Y=.565
LINE,    L47,   HARROW, X=.125, Y=.565, X=.125, Y=.564
TEXT,    TXT23, TEXT=LO2, X=.125, Y=.584
TEXT,    TXT28, TEXT=SYNTHESIZER 4, X=.125, Y=.599

# Bandpass Filter
BOX,     B100,  X1=.175, Y1=.460, X2=.300, Y2=.510, HIDEREF
TEXT,    TXT12, TEXT=BPF,       X=.237, Y=.475
TEXT,    TXT13, TEXT=8.5-10.35, X=.237, Y=.495
LINE,    L3,    X=.300,  Y=.485, X=.325, Y=.485

# -5 V Supply
FIELD, SUPPLY_8, FTYPE=REAL, NCHAR=6, OUTLINED, 3D, 
		 X1=.225, Y1=.525, X2=.300, Y2=.545
TEXT, TS1, TEXT=-5V:, X=.195, Y=.535

# Amplifier
AMP,     A1,    X1=.325, Y1=.460, X2=.375, Y2=.510, HIDEREF
LINE,    L4,    X=.375,  Y=.485,  X=.400,  Y=.485

# Mixer and line to LO3 Synthesizer
MIXER,   MX3,   X=.425,  Y=.485,  RADIUS=.025, HIDEREF
LINE,    L5,    X=.450,  Y=.485,  X=.475,  Y=.485
LINE,    L48,   X=.425,  Y=.510,  X=.425, Y=.565
LINE,    L49,   HARROW,  X=.425, Y=.565, X=.425, Y=.564
TEXT,    TXT24, TEXT=LO3, X=.425, Y=.585

# Low Pass Filter
BOX,     B101,  X1=.475, Y1=.460, X2=.525, Y2=.510, HIDEREF
TEXT,    TXT10, TEXT=LPF,  X=.500, Y=.475
TEXT,    TXT11, TEXT=2.2,  X=.500, Y=.495
LINE,    L6,    X=.525,  Y=.485,  X=.550,  Y=.485

# Amplifier
AMP,     A2,    X1=.550, Y1=.460, X2=.600, Y2=.510, HIDEREF
LINE,    L7,    X=.600,  Y=.485,  X=.625,  Y=.485

# Digital Attenuator and its control field
BOX,     B102,  HIDEREF, X1=.625, Y1=.460, X2=.650, Y2=.510
ATTEN1,  ATT100,HIDEREF, VARIABLE,X1=.612, Y1=.460, X2=.662, Y2=.510

FIELD,   AT8,   FTYPE=REAL,  NCHAR=6, OUTLINED, 3D, EDITABLE, MIN=0, MAX=31.875,
		INVERTIBLE, LABEL=(dB) , X1=.600, Y1=.422, X2=.700, Y2=.447

# 10dB directional coupler and attenuator
LINE,    L8,    X=.650, Y=.485,  X=.741, Y=.485
BOX,     B105,  HIDEREF, X1=.670, Y1=.470, X2=.720, Y2=.500
LINE,    L9,    X=.675, Y=.489, X=.690, Y=.489
LINE,    L10,   X=.690, Y=.489, X=.690, Y=.535
LINE,    L11,   X=.690, Y=.535, X=.450, Y=.535
LINE,    L12,   X=.450, Y=.535, X=.450, Y=.610
LINE,    L13,   X=.450, Y=.610, X=.522, Y=.610

ATTEN1,  ATT101, HIDEREF, X1=.460, Y1=.585, X2=.510, Y2=.635
BOX,     B104,   HIDEREF, X1=.472, Y1=.575, X2=.497, Y2=.645

# make a diode from an AMP and a LINE
AMP,     A103, HIDEREF, X1=.522, Y1=.595, X2=.547, Y2=.625
LINE,    L105, X=.547, Y=.595, X=.547, Y=.625
# end of diode

LINE,    L106, HARROW, X=.547, Y=.610, X=.595, Y=.610
# Front Panel Meter
FONT,    DEFAULT, X=.03, Y=.03
TEXT,    TXT101,  TEXT=ANALOG POWER, X=.657, Y=.580
FIELD,   AP8,     FTYPE=REAL,  NCHAR=5, OUTLINED, 3D,
	 x1=.595, y1=.597, x2=.720, y2=.622

# SP4T Output Selection Switch
SPNTSW,  S16,   NTHROWS=4, X1=.745, Y2=.510, X2=.765, Y1=.460, HIDEREF
TEXT,    TXT26, TEXT=SW2, X=.755, Y=.525

# Line to output J3
LINE,    L14,   X=.765,  Y=.460, X=.785, Y=.460
LINE,    L15,   X=.785,  Y=.460, X=.785, Y=.410
LINE,    L16,   HARROW,  X=.785,  Y=.410, X=.915, Y=.410
TEXT,    TXT16, TEXT=J3, X=.940, Y=.410

# Line through Bandpass filter to output J4
LINE,    L17,    X=.765,  Y=.476, X=.800, Y=.476
LINE,    L18,    X=.800,  Y=.476, X=.800, Y=.445
LINE,    L19,    X=.800,  Y=.445, X=.815, Y=.445
BOX,     B104,   HIDEREF, X1=.815, Y1=.465, X2=.890, Y2=.425
TEXT,    TXT12,  TEXT=BPF, X=.855, Y=.435
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT13,  TEXT=0.5-1.0, X=.857, Y=.453
LINE,    L20,    HARROW,  X=.890,  Y=.445, X=.915, Y=.445
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT17,  TEXT=J4, X=.940, Y=.445

# Line to output J9
LINE,    L21,   HARROW,  X=.765, Y=.493, X=.915, Y=.493
TEXT,    TXT18, TEXT=J9, X=.940, Y=.493

# Line through Low Pass Filter to Power Divider
LINE,    L22,    X=.765, Y=.510, X=.800, Y=.510
LINE,    L23,    X=.800, Y=.510, X=.800, Y=.535
LINE,    L24,    X=.800, Y=.535, X=.815, Y=.535
BOX,     B105,   HIDEREF, X1=.815, Y1=.555, X2=.890, Y2=.515
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT14,  TEXT=LPF, X=.855, Y=.525
FONT,    SMALL,  WIDTH=.0118, HEIGHT=.02
TEXT,    TXT15,  TEXT=.55 GHZ, X=.855, Y=.541
LINE,    L25,    X=.890, Y=.535, X=.897, Y=.535
LINE,    L26,    X=.897, Y=.535, X=.897, Y=.565
LINE,    L27,    X=.897, Y=.565, X=.750, Y=.565
LINE,    L28,    X=.750, Y=.565, X=.750, Y=.630
LINE,    L29,    X=.750, Y=.630, X=.780, Y=.630
BOX,     B106,   HIDEREF, X1=.780, Y1=.603, X2=.835, Y2=.655
PWRDIV,  PD1,    X1=.780, Y1=.610, X2=.825, Y2=.650, HIDEREF

# Line through amplifier to output J5
LINE,    L30,    X=.825, Y=.610, X=.840, Y=.610
LINE,    L31,    X=.840, Y=.610, X=.840, Y=.590
LINE,    L32,    X=.840, Y=.590, X=.870, Y=.590
AMP,     A6,     X1=.870, Y1=.580, X2=.895, Y2=.600, HIDEREF
LINE,    L33,    HARROW, X=.895, Y=.590, X=.915, Y=.590
FONT,    DEFAULT,X=.03, Y=.03
TEXT,    TXT19,  TEXT=J5, X=.940, Y=.590

# Line through amplifier to output J6
LINE,    L34,   X=.797, Y=.630, X=.810, Y=.620
LINE,    L35,   X=.810, Y=.620, X=.870, Y=.620
AMP,     A5,    X1=.870, Y1=.610, X2=.895, Y2=.630, HIDEREF
LINE,    L36,   HARROW, X=.895, Y=.620, X=.915, Y=.620
TEXT,    TXT20, TEXT=J6, X=.940, Y=.620

# Line through amplifier to output J7
LINE,    L37,   X=.797, Y=.630, X=.810, Y=.640
LINE,    L38,   X=.810, Y=.640, X=.850, Y=.640
LINE,    L39,   X=.850, Y=.640, X=.850, Y=.645
LINE,    L40,   X=.850, Y=.645, X=.870, Y=.645
AMP,     A4,    X1=.870, Y1=.635, X2=.895, Y2=.655, HIDEREF
LINE,    L41,   HARROW, X=.895, Y=.645, X=.915, Y=.645
TEXT,    TXT21, TEXT=J7, X=.940, Y=.645

# Line through amplifier to output J8
LINE,    L42,   X=.825, Y=.650, X=.840, Y=.650
LINE,    L43,   X=.840, Y=.650, X=.840, Y=.670
LINE,    L44,   X=.840, Y=.670, X=.870, Y=.670
AMP,     A3,    X1=.870, Y1=.660, X2=.895, Y2=.680, HIDEREF
LINE,    L45,   HARROW, X=.895, Y=.670, X=.915, Y=.670
TEXT,    TXT22, TEXT=J8, X=.940, Y=.670


