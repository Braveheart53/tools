#
# A Schematic file for the S-Band RX control panel under "M.EXE"
#
#
# 6-20-97
###########################################################################
#
# Schematic 1
#
#########################################################################

SCHEMATIC,SCH1, TITLE=S-Band RX, WIDTH=.976, HEIGHT=.713
TEXT,    TXT0, TEXT=S-Band 1.73-2.6 GHz RECEIVER,   X=.487, Y=.011
LINE,    L0,   X=0.0, Y=.020, X=.976, Y=.020
FONT, SMALL, WIDTH=0.01, HEIGHT=0.015
TEXT,    TXT1, TEXT=Cryo States,   X=.1, Y=.035
BUTTON,  C1A,  TEXT=Pump, TOGGLE, x1=.075, y1=.050, x2=.150, y2=.075
BUTTON,  C1B,  TEXT=Cool, TOGGLE, x1=.075, y1=.075, x2=.150, y2=.100
BUTTON,  C1C,  TEXT=Heat, TOGGLE, x1=.075, y1=.100, x2=.150, y2=.125
BUTTON,  C1D,  TEXT=Off,  TOGGLE, x1=.075, y1=.126, x2=.150, y2=.150
LED, LED01, X=.0620, Y=.0620, RADIUS=.008, HIDEREF
LED, LED02, X=.0620, Y=.0870, RADIUS=.008, HIDEREF
LED, LED03, X=.0620, Y=.1120, RADIUS=.008, HIDEREF
LED, LED04, X=.0620, Y=.1370, RADIUS=.008, HIDEREF
BUTTON,  BTTN1, x1=.075, y1=.160, x2=.200, y2=.185, OUTLINED,		
         TEXT=Poll Off, TOGGLE
BUTTON,  BTTN2, x1=.075, y1=.190, x2=.175, y2=.215, OUTLINED, TEXT=Init
FIELD,   M1,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=15K Plate T=, x1=.380, y1=.050, x2=.475, y2=.072
FIELD,   M2,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=50K Plate T=, x1=.380, y1=.075, x2=.475, y2=.097
FIELD,   M3,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Ambient T=, x1=.380, y1=.100, x2=.475, y2=.122
FIELD,   M5,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Dewar Vac=,  x1=.380, y1=.137, x2=.475, y2=.162
FIELD,   M6,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Pump Vac=,  x1=.380, y1=.163, x2=.475, y2=.187
FIELD,   M7,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Noise Src Supply Voltage(R)=,
	       x1=.900, y1=.050, x2=.975, y2=.072
FIELD,   M8,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Noise Src Supply Voltage(L)=,
	       x1=.900, y1=.075, x2=.975, y2=.097
FIELD,   M9,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Noise Src Current (R)=,
	       x1=.900, y1=.100, x2=.975, y2=.122
FIELD,   M10,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.1lf,
	       LABEL=Noise Src Current (L)=,
	       x1=.900, y1=.125, x2=.975, y2=.147
# Power supply monitors
FIELD, M11, FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.3lf,
       LABEL=+15 V Supply=, X1=.900, Y1=.163, X2=.975, Y2=.187
FIELD, M12, FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.3lf,
       LABEL=-15 V Supply=, X1=.900, Y1=.190, X2=.975, Y2=.215
FIELD, M14, FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, FORMAT=%.3lf,
       LABEL=+5 V Supply=, X1=.900, Y1=.218, X2=.975, Y2=.243
# DEWAR OUTLINE
LINE,    L1,   PATTERN=0x7777,
	       x=.070, y=.350, x=.245, y=.350, x=.245, y=.600,
	       x=.070, y=.600, x=.070, y=.350
# ANTENNAE AND WIRES UP TO AMPS
ANTENNA, ANT1, x1=.010, y1=.450, x2=.060, y2=.500, HIDEREF
LINE,    L2,   X=.060, Y=.475, X=.095, Y=.475
LINE,    L3,   X=.170, Y=.400, X=.095, Y=.400,
	       X=.095, Y=.550, X=.170, Y=.550
# RF COUPLER'S, POWER DIVIDERS, SW1, SW2, SW3, SW4, NOISE SOURCES 
# R-channel
RFCOUPLER, RFC1, X1=.107, Y1=.375, X2=.132, Y2=.390, ROT=90, HIDEREF
LINE,      L4,   X=.107, Y=.375, X=.107, Y=.312, X=.200, Y=.312
SPSTSW,    SW1,  X1=.200, Y1=.295, X2=.237, Y2=.312, HIDEREF
LINE,      L5,   X=.237,  Y=.312,  X=.287,  Y=.312
BOX,       B1,   X1=.287, Y1=.287, X2=.375, Y2=.337, HIDEREF
TEXT,      TXT2, TEXT=Noise, X=.330, Y=.300
TEXT,      TXT3, TEXT=Source, X=.330, Y=.325
LINE,      L6,   X=.375,  Y=.312,  X=.400,  Y=.312
SPSTSW,    SW3,  X1=.400, Y1=.295, X2=.437, Y2=.312, HIDEREF
LINE,      L7,   X=.437, Y=.312, X=.475, Y=.312, X=.475, Y=.287
TEXT,      TXT4, TEXT=+20 Vo lts, X=.475, Y=.270 
# L-channel
RFCOUPLER, RFC2, X1=.107, Y1=.560, X2=.132, Y2=.575,  HIDEREF
LINE,      L8,   X=.107, Y=.575, X=.107, Y=.637, X=.200, Y=.637
SPSTSW,    SW2,  X1=.200, Y1=.620, X2=.237, Y2=.637, HIDEREF
LINE,      L9,   X=.237,  Y=.637,  X=.287,  Y=.637
BOX,       B2,   X1=.287, Y1=.612, X2=.375, Y2=.662, HIDEREF
TEXT,      TXT5, TEXT=Noise, X=.330, Y=.630
TEXT,      TXT6, TEXT=Source, X=.330, Y=.650
LINE,      L10,  X=.375,  Y=.637,  X=.400,  Y=.637
SPSTSW,    SW4,  X1=.400, Y1=.620, X2=.437, Y2=.637, HIDEREF
LINE,      L11,  X=.437, Y=.637, X=.475, Y=.637, X=.475, Y=.662
TEXT,      TXT7, TEXT=+20 Volts, X=.475, Y=.680 
# EXTernal controls for Noise Cal
FIELD,   C4A,  FTYPE=STRING, NCHAR=10, OUTLINED,
	       TEXT=EXT=OFF,  x1=.225, y1=.237, x2=.340, y2=.262
LINE,    L12,  X=.225, Y=.250, X=.212, Y=.250, X=.212, Y=.287
FIELD,   C4B,  FTYPE=STRING, NCHAR=10, OUTLINED,
	       TEXT=EXT=OFF,  x1=.225, y1=.675, x2=.340, y2=.700
LINE,    L13,  X=.225, Y=.687, X=.212, Y=.687, X=.212, Y=.650 
# Bias Supply and switches
TEXT,    TXT8, TEXT=Bias,   X=.340,  Y=.445
TEXT,    TXT9, TEXT=Supply, X=.340,  Y=.460
LINE,    L14,  X=.307, Y=.450, X=.282, Y=.450
SPSTSW,  SW9,  X1=.257, Y1=.430, X2=.282, Y2=.450, HIDEREF
LINE,    L15,  X=.257, Y=.450, X=.195, Y=.450, X=.195, Y=.412
TEXT,    TXT10,TEXT=Bias,   X=.340,  Y=.495
TEXT,    TXT11,TEXT=Supply, X=.340,  Y=.510
LINE,    L16,  X=.307, Y=.500, X=.282, Y=.500
SPSTSW,  SW10, X1=.257, Y1=.480, X2=.282, Y2=.500, HIDEREF
LINE,    L17,  X=.257, Y=.500, X=.195, Y=.500, X=.195, Y=.537 
# Amps out to LIN/CIRC select
TEXT,    TXT100, TEXT=R-Channel, X=.145, Y=.430
AMP,     A1,   X1=.170, Y1=.375, X2=.220, Y2=.425, HIDEREF, LINK=SCH2
LINE,    L18,  X=.220,  Y=.400,  X=.282,  Y=.400
AMP,     A3,   X1=.282, Y1=.375, X2=.332, Y2=.425, HIDEREF
LINE,    L19,  X=.332,  Y=.400,  X=.382,  Y=.400
TEXT,    TXT101, TEXT=L-Channel, X=.145, Y=.510
AMP,     A2,   X1=.170, Y1=.525, X2=.220, Y2=.575, HIDEREF, LINK=SCH2
LINE,    L20,  X=.220,  Y=.550,  X=.282,  Y=.550 
AMP,     A4,   X1=.282, Y1=.525, X2=.332, Y2=.575, HIDEREF
LINE,    L21,  X=.332,  Y=.550,  X=.382,  Y=.550
# From LIN/CIRC select to Filter Select
BOX,     B50,  X1=.382, Y1=.375, X2=.482, Y2=.575, HIDEREF, LINK=SCH3
TEXT, TXT200, TEXT=Lin/Circ, x=.432, y=.400
TEXT, TXT201, TEXT=Select, x=.432, y=.425
FIELD,   M13,  FTYPE=STRING, NCHAR=10, 3D, OUTLINED, LINK=SCH3,
	       TEXT=LINEAR,  x1=.384, y1=.475, x2=.480, y2=.500
LINE, L30, X=.482, Y=.400, X=.590, Y=.400
LINE, L31, X=.482, Y=.550, X=.590, Y=.550
LINE,  L66, X=.718, Y=.550, X=.745, Y=.550
LINE,  L67, X=.718, Y=.400, X=.745, Y=.400
# Filter Select to Mixers
TEXT, TXT300, TEXT=Filter Select, x=.655, y=.340
BOX,    B51,   X1=.590, Y1=.360, X2=.718, Y2=.439, HIDEREF
BUTTON, BSW7B, TEXT=BPF 2.10-2.40, X1=.592, Y1=.362, X2=.717, Y2=.387
BUTTON, BSW7C, TEXT=BPF 1.68-2.65, X1=.592, Y1=.387, X2=.717, Y2=.412
BUTTON, BSW7A, TEXT=    SPARE    , X1=.592, Y1=.412, X2=.717, Y2=.437
BOX,    B52,   X1=.590, Y1=.510, X2=.718, Y2=.589, HIDEREF
BUTTON, BSW8B, TEXT=BPF 2.10-2.40, X1=.592, Y1=.512, X2=.717, Y2=.537
BUTTON, BSW8C, TEXT=BPF 1.68-2.65, X1=.592, Y1=.537, X2=.717, Y2=.562
BUTTON, BSW8A, TEXT=    SPARE    , X1=.592, Y1=.562, X2=.717, Y2=.587
# Mixers and LO, IF
LINE,  L74, X=.743, Y=.400, X=.762, Y=.400
LINE,  L75, X=.743, Y=.550, X=.762, Y=.550
MIXER,   MX1,  x=.787,  Y=.400,  RADIUS=.025, HIDEREF
MIXER,   MX2,  x=.787,  Y=.550,  RADIUS=.025, HIDEREF
LINE, L40, X=.787, Y=.375, X=.787, Y=.325, X=.825, Y=.325
AMP,  A10, X1=.825, Y1=.300, X2=.875, Y2=.350, HIDEREF
LINE, L41, X=.875, Y=.325, X=.937, Y=.325
TEXT, TXT300, TEXT=IF Output, X=.925, Y=.312
LINE, L50, X=.787, Y=.575, X=.787, Y=.625, X=.825, Y=.625
AMP,  A20, X1=.825, Y1=.600, X2=.875, Y2=.650, HIDEREF
LINE, L51, X=.875, Y=.625, X=.937, Y=.625
TEXT, TXT400, TEXT=IF Output, X=.925, Y=.612
TEXT, TXT401, TEXT=LO Input, X=.935, Y=.455
LINE, L60, X=.950, Y=.475, X=.887, Y=.475
AMP,  A30, X1=.837, Y1=.450, X2=.887, Y2=.500, ROT=180, HIDEREF
LINE, L61, X=.837, Y=.475, X=.812, Y=.475
LINE, L62, X=.787, Y=.425, X=.787, Y=.462, X=.800, Y=.462,
	   X=.812, Y=.475, X=.800, Y=.487, X=.787, Y=.487,
	   X=.787, Y=.525
FIELD,   M4,  FTYPE=REAL, NCHAR=6, 3D, OUTLINED, TEXT=XXX,
	      x1=.850, y1=.537, x2=.937, y2=.562
TEXT, TXT402, TEXT=LO PWR, X=.887, Y=.520
LINE, L70, X=.850, Y=.550, X=.830, Y=.550, X=.830, Y=.480, X=.810, Y=.480
#########################################################################
#
# Schematic 2
#
#########################################################################
SCHEMATIC,SCH2, TITLE=????, WIDTH=.976, HEIGHT=.7
TEXT,    TXT0, TEXT=1.73-2.6 GHz S-Band RECEIVER, X=.487, Y=.011
LINE,    L0,   X=0.0, Y=.020, X=.976, Y=.020
FIELD,   F2,   FTYPE=STRING, NCHAR=25, OUTLINED, INVERTIBLE,
	       TEXT=Return, x1=.025, y1=.125, x2=.125, y2=.150, LINK=SCH1
FIELD,   F1,   FTYPE=STRING, NCHAR=30, OUTLINED,
	       TEXT=XX Cryogenic Amplifier,
	       x1=.300, y1=.175, x2=.600, y2=.225
TEXT,    TXT1, X=.250, Y=.287,  TEXT=1st Stage
FIELD,   M1,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
	       LABEL=VG = , x1=.212, y1=.312, x2=.300, y2=.337
TEXT,    TXT3, X=.125, Y=.387, TEXT=Input
LINE,    L1,   X=.250, Y=.337, X=.250, Y=.375
TEXT,    TXT2, X=.537, Y=.275,  TEXT=2nd & 3rd Stage
FIELD,   M2,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
	       LABEL=VG = , x1=.475, y1=.300, x2=.562, y2=.325
LINE,    L2,   X=.512, Y=.325, X=.512, Y=.350
LINE,    L3,   X=.162, Y=.387, X=.225, Y=.387
AMP,     A1,   X1=.225, Y1=.362, X2=.275, Y2=.412, HIDEREF
LINE,    L4,   X=.275, Y=.387, X=.412, Y=.387
AMP,     A2,   X1=.412, Y1=.362, X2=.462, Y2=.412, HIDEREF
LINE,    L5,   X=.462, Y=.387, X=.600, Y=.387
AMP,     A3,   X1=.600, Y1=.362, X2=.650, Y2=.412, HIDEREF
LINE,    L6,   X=.437, Y=.375, X=.437, Y=.350, X=.625, Y=.350, X=.625, Y=.375
LINE,    L7,   X=.650, Y=.387, X=.725, Y=.387
TEXT,    TXT4, X=.775, Y=.387, TEXT=Output
LINE,    L8,   X=.625, Y=.400, X=.625, Y=.437, X=.767, Y=.437,
	       X=.767, Y=.475
ATTEN2,  ATU1, X1=.712, Y1=.475, X2=.812, Y2=.575, VARIABLE, ROT=90, HIDEREF
TEXT,    TXT5, X=.812, Y=.512, TEXT=Gain
TEXT,    TXT6, X=.850, Y=.537, TEXT=Adjustment
TEXT,    TXT6, X=.825, Y=.562, TEXT=Factor
FIELD,   C1,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, EDITABLE,
	       FORMAT=%.2lf, MAX=10.0, MIN=-10.0,
	       x1=.825, y1=.575, x2=.930, y2=.600
GROUND,  GND1, X1=.150, Y1=.575, X2=.200, Y2=.625
LINE,    L9,   X=.175, Y=.575, X=.175, Y=.487, X=.225, Y=.487
LED,     LED1, X=.237, Y=.487, RADIUS=.012, HIDEREF
LINE,    L10,  X=.250, Y=.487, X=.412, Y=.487
LED,     LED2, X=.425, Y=.487, RADIUS=.012, HIDEREF
LINE,    L11,  X=.437, Y=.487, X=.600, Y=.487
LED,     LED3, X=.612, Y=.487, RADIUS=.012, HIDEREF
LINE,    L12,  X=.625, Y=.487, X=.650, Y=.487, X=.650, Y=.550,
	       X=.562, Y=.550
RESISTOR, R1,  X1=.537, Y1=.542, X2=.562, Y2=.556, ROT=90, HIDEREF
LINE,    L13,  X=.537, Y=.550, X=.412, Y=.550
RESISTOR, R2,  X1=.387, Y1=.542, X2=.412, Y2=.556, ROT=90, HIDEREF
LINE,    L14,  X=.387, Y=.550, X=.375, Y=.550
TEXT,    TXT8, X=.337, Y=.550, TEXT=+15V
LINE,    L15,  X=.487, Y=.550, X=.487, Y=.610, PATTERN=0X1111, HARROW, TDOT
FIELD,   M3,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
	       LABEL=LED Voltage = ,
	       x1=.537, y1=.612, x2=.625, y2=.637
LINE,    L20,  X=.237, Y=.412, X=.237, Y=.475, PATTERN=0X1111
LINE,    L21,  X=.425, Y=.412, X=.425, Y=.475, PATTERN=0X1111
LINE,    L22,  X=.612, Y=.412, X=.612, Y=.475, PATTERN=0X1111
LINE,    L22,  X=.762, Y=.575, X=.762, Y=.587,
	       X=.825, Y=.587, PATTERN=0X1111
#########################################################################
#
# Schematic 3 - LINEAR/CIRCULAR SELECT
#
#########################################################################
SCHEMATIC,SCH3, TITLE=????, WIDTH=.976, HEIGHT=.7
TEXT,    TXT0, TEXT=S-Band LINEAR/CIRCULAR Select,   X=.487, Y=.010
LINE,    L0,   X=0.0, Y=.020, X=.976, Y=.020
BOX, B0, X1=.025, Y1=.025, X2=.125, Y2=.050, HIDEREF, LINK=PREVIOUS
TEXT, TXT1, TEXT=RETURN, X=.075, Y=.035
TEXT, TXT2, TEXT=R-Channel, X=.137, Y=.075
LINE, L1, X=.025, Y=.100, X=.275, Y=.100
TRANSFERSW, SW9A, X1=.275, Y1=.100, X2=.325, Y2=.150, HIDEREF
LINE, L2, X=.325, Y=.100, X=.625, Y=.100
LINE, L3, X=.275, Y=.150, X=.212, Y=.150, X=.212, Y=.337, X=.300, Y=.337
BOX,  B1, X1=.300, Y1=.325, X2=.375, Y2=.425, HIDEREF
TEXT, TXT3, TEXT=90 DEG, X=.337, Y=.350
TEXT, TXT4, TEXT=Hybrid, X=.337, Y=.370
LINE, L4, X=.375, Y=.337, X=.475, Y=.337, X=.475, Y=.200
LINE, L5, X=.475, Y=.200, X=.475, Y=.150, X=.325, Y=.150
LINE, L6, X=.275, Y=.550, X=.212, Y=.550, X=.212, Y=.412, X=.300, Y=.412
LINE, L7, X=.375, Y=.412, X=.475, Y=.412, X=.475, Y=.550, X=.325, Y=.550
TEXT, TXT10, TEXT=L-Channel, X=.137, Y=.575
LINE, L10, X=.025, Y=.600, X=.275, Y=.600
TRANSFERSW, SW9B, X1=.275, Y1=.550, X2=.325, Y2=.600, HIDEREF
LINE, L11, X=.325, Y=.600, X=.625, Y=.600
# Channel Crossover Switch and wires
TRANSFERSW, SW11, X1=.650, Y1=.325, X2=.700, Y2=.375, HIDEREF
LINE, L12, X=.625, Y=.100, X=.625, Y=.325, X=.650, Y=.325
LINE, L13, X=.625, Y=.600, X=.625, Y=.375, X=.650, Y=.375
LINE, L14, X=.700, Y=.325, X=.725, Y=.325, X=.725, Y=.100
LINE, L15, X=.700, Y=.375, X=.725, Y=.375, X=.725, Y=.600
# Outgoing signal
LINE, L16, X=.725, Y=.100, X=.975, Y=.100, HARROW
LINE, L17, X=.725, Y=.600, X=.975, Y=.600, HARROW
TEXT, TXT11, TEXT=R-Channel, X=.900, Y=.075
TEXT, TXT12, TEXT=L-Channel, X=.900, Y=.575