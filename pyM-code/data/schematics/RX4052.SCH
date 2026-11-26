#
# Schematic file for the 40-52 GHz RX control panel under "M.EXE"
#
# Amy Shelton 04/27/00
#

#
# Schematic 1
#

SCHEMATIC,SCH1, TITLE=40-52 GHz RX, 
                WIDTH=.976, HEIGHT=.713

TEXT,    TXT0, TEXT=40-52 GHz RECEIVER (Beams 1 and 2),   
               X=.487, Y=.011
LINE,    L0,   X=0.0, Y=.020, X=.976, Y=.020

FONT, SMALL, WIDTH=0.01, HEIGHT=0.015

TEXT,    TXT1, TEXT=Cryo States,   X=.1, Y=.035

BUTTON,  C1A,  TEXT=Pump, TOGGLE, 
               x1=.075, y1=.050, x2=.150, y2=.075
BUTTON,  C1B,  TEXT=Cool, TOGGLE, 
               x1=.075, y1=.075, x2=.150, y2=.100
BUTTON,  C1C,  TEXT=Heat, TOGGLE, 
               x1=.075, y1=.100, x2=.150, y2=.125
BUTTON,  C1D,  TEXT=Off,  TOGGLE, 
               x1=.075, y1=.126, x2=.150, y2=.150

LED, LED01, X=.0620, Y=.0620, RADIUS=.008, HIDEREF
LED, LED02, X=.0620, Y=.0870, RADIUS=.008, HIDEREF
LED, LED03, X=.0620, Y=.1120, RADIUS=.008, HIDEREF
LED, LED04, X=.0620, Y=.1370, RADIUS=.008, HIDEREF

BUTTON,  BTTN1, x1=.075, y1=.160, x2=.200, y2=.185, OUTLINED,
		TEXT=Poll Off, TOGGLE
BUTTON,  BTTN2, x1=.075, y1=.190, x2=.175, y2=.215, OUTLINED, 
                TEXT=Init

FIELD,   M1,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=15K Plate T=, 
               x1=.380, y1=.050, x2=.475, y2=.072
FIELD,   M2,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=50K Plate T=, 
               x1=.380, y1=.075, x2=.475, y2=.097
FIELD,   M3,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=Ambient T=, 
               x1=.380, y1=.100, x2=.475, y2=.122
FIELD,   M4,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=LO PWR (V)=, 
               X1=.380, Y1=.200, X2=.475, Y2=.225
FIELD,   M5,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Dewar Vac=,  
               x1=.380, y1=.137, x2=.475, y2=.162
FIELD,   M6,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Pump Vac=,  
               x1=.380, y1=.163, x2=.475, y2=.187
FIELD,   M7,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Noise Src Supply Voltage(RCP)=,
	       x1=.900, y1=.050, x2=.975, y2=.072
FIELD,   M8,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Noise Src Supply Voltage(LCP)=,
	       x1=.900, y1=.075, x2=.975, y2=.097
FIELD,   M9,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Noise Src Current (RCP)=,
	       x1=.900, y1=.100, x2=.975, y2=.122
FIELD,   M10,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=Noise Src Current (LCP)=,
	       x1=.900, y1=.125, x2=.975, y2=.147
FIELD,   M11,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=8, OUTLINED,
               FORMAT=%x, LABEL=RX ID=,
               x1=.900, y1=.187, x2=.975, y2=.209
FIELD,   M12,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=8, OUTLINED,
               FORMAT=%x, LABEL=Switch Status Monitor=,
               x1=.900, y1=.162, x2=.975, y2=.184

# AMP RA OUT TO MIXER, SWITCH, AMP
LINE,        L2,  X=.032,  Y=.277,  X=.082,  Y=.277
AMP,        ARA, X1=.082, Y1=.252, X2=.132, Y2=.302, 
                 HIDEREF, LINK=SCH3
TEXT,      TXT2,  X=.100,  Y=.277, TEXT=RA
LINE,        L3,  X=.132,  Y=.277,  X=.275,  Y=.277
MIXER,      MX1,  X=.300,  Y=.277, RADIUS=.025, HIDEREF
LINE,        L4,  X=.325,  Y=.277,  X=.700,  Y=.277
TRANSFERSW, SW1, X1=.700, Y1=.277, X2=.725, Y2=.302, HIDEREF
LINE,        L5,  X=.725,  Y=.277,  X=.750,  Y=.277,
                  X=.750,  Y=.227,  X=.775,  Y=.227
AMP,         A1, X1=.775, Y1=.202, X2=.825, Y2=.252, HIDEREF
LINE,        L6,  X=.825,  Y=.227,  X=.900,  Y=.227

# RA AND LA COUPLER OUT TO NOISE SOURCE
RFCOUPLER, RFC1, X1=.037, Y1=.287, X2=.062, Y2=.337, ROT=0, HIDEREF
RFCOUPLER, RFC2, X1=.062, Y1=.337, X2=.037, Y2=.387, ROT=180, HIDEREF
LINE,        L7,  X=.037,  Y=.337,  X=.152,  Y=.337
BUTTON,     NS1, TEXT=NSA, TOGGLE, 
                  X1=.152, Y1=.315, X2=.252, Y2=.365

# AMP LA OUT TO MIXER, SWITCH, AMP
LINE,        L8,  X=.032,  Y=.397,  X=.082,  Y=.397
AMP,        ALA, X1=.082, Y1=.372, X2=.132, Y2=.422, HIDEREF, LINK=SCH3
TEXT,      TXT5,  X=.100,  Y=.397, TEXT=LA
LINE,        L9,  X=.132,  Y=.397,  X=.275,  Y=.397
MIXER,      MX2,  X=.300,  Y=.397, RADIUS=.025, HIDEREF
LINE,       L10,  X=.325,  Y=.397,  X=.650,  Y=.397,
                  X=.650,  Y=.615,  X=.700,  Y=.615
LINE,       L11,  X=.725,  Y=.615,  X=.750,  Y=.615,
                  X=.750,  Y=.575,  X=.775,  Y=.575
AMP,         A2, X1=.775, Y1=.550, X2=.825, Y2=.600, HIDEREF
LINE,       L12,  X=.825,  Y=.575,  X=.900,  Y=.575

# AMP RB OUT TO MIXER, SWITCH, AMP
LINE,       L13,  X=.032,  Y=.525,  X=.082,  Y=.525  
AMP,        ARB, X1=.082, Y1=.500, X2=.132, Y2=.550, 
            HIDEREF, LINK=SCH3
TEXT,      TXT6,  X=.100,  Y=.525, TEXT=RB
LINE,       L14,  X=.132,  Y=.525,  X=.275,  Y=.525
MIXER,      MX3,  X=.300,  Y=.525, RADIUS=.025, HIDEREF
LINE,       L15,  X=.325,  Y=.525,  X=.660,  Y=.525,
                  X=.660,  Y=.302,  X=.700,  Y=.302
LINE,       L16,  X=.725,  Y=.302,  X=.750,  Y=.302, 
                  X=.750,  Y=.332,  X=.775,  Y=.332
AMP,         A3, X1=.775, Y1=.307, X2=.825, Y2=.357, HIDEREF
LINE,       L17,  X=.825,  Y=.332,  X=.900,  Y=.332

# RB AND LB COUPLER OUT TO NOISE SOURCE
RFCOUPLER, RFC3, X1=.037, Y1=.535, X2=.062, Y2=.585, ROT=0, HIDEREF
RFCOUPLER, RFC4, X1=.062, Y1=.565, X2=.037, Y2=.635, ROT=180, HIDEREF
LINE,       L18,  X=.037,  Y=.585,  X=.152,  Y=.585
BUTTON,     NS2, TEXT=NSB, TOGGLE, 
                  X1=.152, Y1=.560, X2=.252, Y2=.610

# AMP LB OUT TO MIXER, SWITCH, AMP
LINE,       L19,  X=.032,  Y=.645,  X=.082,  Y=.645
AMP,        ALB, X1=.082, Y1=.620, X2=.132, Y2=.670, 
                 HIDEREF, LINK=SCH3
TEXT,      TXT7,  X=.100,  Y=.645, TEXT=LB
LINE,       L20,  X=.132,  Y=.645,  X=.275,  Y=.645
MIXER,      MX4,  X=.300,  Y=.645, RADIUS=.025, HIDEREF
LINE,       L21,  X=.325,  Y=.640,  X=.700,  Y=.640
TRANSFERSW, SW2, X1=.700, Y1=.640, X2=.725, Y2=.615, HIDEREF
LINE,       L22,  X=.725,  Y=.640,  X=.750,  Y=.640,
                  X=.750,  Y=.675,  X=.775,  Y=.675:109

AMP,         A4, X1=.775, Y1=.650, X2=.825, Y2=.700, HIDEREF
LINE,       L23,  X=.825,  Y=.675,  X=.900,  Y=.675

# LO INPUT TO MIXERS
AMP,        LOI, X1=.600, Y1=.202, X2=.550, Y2=.252, HIDEREF
LINE,       L24,  X=.600,  Y=.227,  X=.650,  Y=.227
TEXT,      TXT8,  X=.670,  Y=.215, TEXT=LO1 Input
RFCOUPLER, RFC5, X1=.515, Y1=.220, X2=.540, Y2=.210, ROT=0, HIDEREF
LINE,       L25,  X=.515,  Y=.210,  X=.480,  Y=.210, HARROW
LINE,       L26,  X=.550,  Y=.227,  X=.500,  Y=.227,
                  X=.500,  Y=.459,  X=.412,  Y=.459
LINE,       L27,  X=.412,  Y=.459,  X=.350,  Y=.325,
                  X=.300,  Y=.325,  X=.300,  Y=.302
LINE,       L28,  X=.412,  Y=.459,  X=.350,  Y=.445,  
                  X=.300,  Y=.445,  X=.300,  Y=.422
LINE,       L29,  X=.412,  Y=.459,  X=.350,  Y=.477,
                  X=.300,  Y=.477,  X=.300,  Y=.500
LINE,       L30,  X=.412,  Y=.459,  X=.350,  Y=.593,
                  X=.300,  Y=.593,  X=.300,  Y=.620

# PCAL INPUT
AMP,        CAL, X1=.825, Y1=.484, X2=.775, Y2=.434, HIDEREF
LINE,       L31,  X=.825,  Y=.459,  X=.875,  Y=.459
TEXT,      TXT9,  X=.900,  Y=.444, TEXT=PCAL Input
LINE,       L32,  X=.775,  Y=.459,  X=.575,  Y=.459
RFCOUPLER, RFC5, X1=.660, Y1=.270, X2=.685, Y2=.260, ROT=0, HIDEREF
LINE,       L33,  X=.575,  Y=.459,  X=.610,  Y=.260, X=.660, Y=.260
RFCOUPLER, RFC6, X1=.660, Y1=.295, X2=.685, Y2=.285, ROT=0, HIDEREF
LINE,       L34,  X=.575,  Y=.459,  X=.640,  Y=.285, X=.660, Y=.285
RFCOUPLER, RFC7, X1=.660, Y1=.607, X2=.685, Y2=.597, ROT=0, HIDEREF
LINE,       L35,  X=.575,  Y=.459,  X=.640,  Y=.597, X=.660, Y=.597
RFCOUPLER, RFC8, X1=.660, Y1=.632, X2=.685, Y2=.622, ROT=0, HIDEREF
LINE,       L36,  X=.575,  Y=.459,  X=.610,  Y=.622, X=.660, Y=.622

BUTTON,  BTTN3,  TEXT=MORE, x1=.400, y1=.660, x2=.525, y2=.700, 
                 OUTLINED, LINK=SCH2

# EXTernal CONTROL BOXES
FIELD,   C1,   FTYPE=STRING, NCHAR=8, OUTLINED,
	       TEXT=CTRL=MCB,  
               x1=.775, y1=.375, x2=.895, y2=.400
LINE,    L37,  X=.775, Y=.387, X=.712, Y=.387, 
               X=.712, Y=.304
FIELD,   C2,   FTYPE=STRING, NCHAR=8, OUTLINED,
	       TEXT=CTRL=MCB,  
               x1=.775, y1=.510, x2=.895, y2=.535
LINE,    L38,  X=.775, Y=.522, X=.712, Y=.522, 
               X=.712, Y=.613
FIELD,   C5,   FTYPE=STRING, NCHAR=8, OUTLINED,
               TEXT=CTRL=MCB,
               x1=.150, y1=.445, x2=.270, y2=.470
LINE,    L39,   X=.210,  Y=.445,  X=.210,  Y=.365
LINE,    L40,   X=.210,  Y=.470,  X=.210,  Y=.560

#
# Schematic 2 - Beams 3 and 4
#

SCHEMATIC,SCH2, TITLE=40-52 GHz RX (Beams 3 and 4), 
                WIDTH=.976, HEIGHT=.713

TEXT,    TXT0, TEXT=40-52 GHz RECEIVER (Beams 3 and 4), X=.487, Y=.011
LINE,    L0,   X=0.0, Y=.020, X=.976, Y=.020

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

FIELD,   M1,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=15K Plate T=, 
               x1=.380, y1=.050, x2=.475, y2=.072
FIELD,   M2,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=50K Plate T=, 
               x1=.380, y1=.075, x2=.475, y2=.097
FIELD,   M3,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=Ambient T=, 
               x1=.380, y1=.100, x2=.475, y2=.122
FIELD,   M4,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=LO PWR (V)=, 
               X1=.380, Y1=.200, X2=.475, Y2=.225
FIELD,   M5,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Dewar Vac=,  
               x1=.380, y1=.137, x2=.475, y2=.162
FIELD,   M6,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Pump Vac=,  
               x1=.380, y1=.163, x2=.475, y2=.187
FIELD,   M7,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Noise Src Supply Voltage(RCP)=,
	       x1=.900, y1=.050, x2=.975, y2=.072
FIELD,   M8,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Noise Src Supply Voltage(LCP)=,
	       x1=.900, y1=.075, x2=.975, y2=.097
FIELD,   M9,   FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED, 
               FORMAT=%.1lf, LABEL=Noise Src Current (RCP)=,
	       x1=.900, y1=.100, x2=.975, y2=.122
FIELD,   M10,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=5, OUTLINED,
               FORMAT=%.1lf, LABEL=Noise Src Current (LCP)=,
	       x1=.900, y1=.125, x2=.975, y2=.147
FIELD,   M11,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=8, OUTLINED,
               FORMAT=%x, LABEL=RX ID=,
               x1=.900, y1=.187, x2=.975, y2=.209
FIELD,   M12,  FTYPE=REAL, 3D, INVERTIBLE, NCHAR=8, OUTLINED,
               FORMAT=%x, LABEL=Switch Status Monitor=,
               x1=.900, y1=.162, x2=.975, y2=.184

# AMP RC OUT TO MIXER, SWITCH, AMP
LINE,        L2,  X=.032,  Y=.277,  X=.082,  Y=.277
AMP,        ARC, X1=.082, Y1=.252, X2=.132, Y2=.302, HIDEREF, LINK=SCH3
TEXT,      TXT2,  X=.100,  Y=.277, TEXT=RC
LINE,        L3,  X=.132,  Y=.277,  X=.275,  Y=.277
MIXER,      MX1,  X=.300,  Y=.277, RADIUS=.025, HIDEREF
LINE,        L4,  X=.325,  Y=.277,  X=.700,  Y=.277
TRANSFERSW, SW3, X1=.700, Y1=.277, X2=.725, Y2=.302, HIDEREF
LINE,        L5,  X=.725,  Y=.277,  X=.750,  Y=.277,
                  X=.750,  Y=.227,  X=.775,  Y=.227
AMP,         A1, X1=.775, Y1=.202, X2=.825, Y2=.252, HIDEREF
LINE,        L6,  X=.825,  Y=.227,  X=.900,  Y=.227

# RC AND LC COUPLER OUT TO NOISE SOURCE
RFCOUPLER, RFC1, X1=.037, Y1=.287, X2=.062, Y2=.337, ROT=0, HIDEREF
RFCOUPLER, RFC2, X1=.062, Y1=.337, X2=.037, Y2=.387, ROT=180, HIDEREF
LINE,        L7,  X=.037,  Y=.337,  X=.152,  Y=.337
BUTTON,     NS3, TEXT=NSC, TOGGLE, 
                  X1=.152, Y1=.315, X2=.252, Y2=.365

# AMP LC OUT TO MIXER, SWITCH, AMP
LINE,        L8,  X=.032,  Y=.397,  X=.082,  Y=.397
AMP,        ALC, X1=.082, Y1=.372, X2=.132, Y2=.422, HIDEREF, LINK=SCH3
TEXT,      TXT5,  X=.100,  Y=.397, TEXT=LC
LINE,        L9,  X=.132,  Y=.397,  X=.275,  Y=.397
MIXER,      MX2,  X=.300,  Y=.397, RADIUS=.025, HIDEREF
LINE,       L10,  X=.325,  Y=.397,  X=.650,  Y=.397,
                  X=.650,  Y=.615,  X=.700,  Y=.615
LINE,       L11,  X=.725,  Y=.615,  X=.750,  Y=.615,
                  X=.750,  Y=.575,  X=.775,  Y=.575
AMP,         A2, X1=.775, Y1=.550, X2=.825, Y2=.600, HIDEREF
LINE,       L12,  X=.825,  Y=.575,  X=.900,  Y=.575

# AMP RD OUT TO MIXER, SWITCH, AMP
LINE,       L13,  X=.032,  Y=.525,  X=.082,  Y=.525  
AMP,        ARD, X1=.082, Y1=.500, X2=.132, Y2=.550, HIDEREF, LINK=SCH3
TEXT,      TXT6,  X=.100,  Y=.525, TEXT=RD
LINE,       L14,  X=.132,  Y=.525,  X=.275,  Y=.525
MIXER,      MX3,  X=.300,  Y=.525, RADIUS=.025, HIDEREF
LINE,       L15,  X=.325,  Y=.525,  X=.660,  Y=.525,
                  X=.660,  Y=.302,  X=.700,  Y=.302
LINE,       L16,  X=.725,  Y=.302,  X=.750,  Y=.302, 
                  X=.750,  Y=.332,  X=.775,  Y=.332
AMP,         A3, X1=.775, Y1=.307, X2=.825, Y2=.357, HIDEREF
LINE,       L17,  X=.825,  Y=.332,  X=.900,  Y=.332

# RD AND LD COUPLER OUT TO NOISE SOURCE
RFCOUPLER, RFC3, X1=.037, Y1=.535, X2=.062, Y2=.585, ROT=0, HIDEREF
RFCOUPLER, RFC4, X1=.062, Y1=.565, X2=.037, Y2=.635, ROT=180, HIDEREF
LINE,       L18,  X=.037,  Y=.585,  X=.152,  Y=.585
BUTTON,     NS4, TEXT=NSD, TOGGLE, 
                  X1=.152, Y1=.560, X2=.252, Y2=.610

# AMP LD OUT TO MIXER, SWITCH, AMP
LINE,       L19,  X=.032,  Y=.645,  X=.082,  Y=.645
AMP,        ALD, X1=.082, Y1=.620, X2=.132, Y2=.670, HIDEREF, LINK=SCH3
TEXT,      TXT9,  X=.100,  Y=.645, TEXT=LD
LINE,       L20,  X=.132,  Y=.645,  X=.275,  Y=.645
MIXER,      MX4,  X=.300,  Y=.645, RADIUS=.025, HIDEREF
LINE,       L21,  X=.325,  Y=.640,  X=.700,  Y=.640
TRANSFERSW, SW4, X1=.700, Y1=.640, X2=.725, Y2=.615, HIDEREF
LINE,       L22,  X=.725,  Y=.640,  X=.750,  Y=.640,
                  X=.750,  Y=.675,  X=.775,  Y=.675:109

AMP,         A4, X1=.775, Y1=.650, X2=.825, Y2=.700, HIDEREF
LINE,       L23,  X=.825,  Y=.675,  X=.900,  Y=.675

# LO INPUT TO MIXERS
AMP,        LOI, X1=.600, Y1=.202, X2=.550, Y2=.252, HIDEREF
LINE,       L24,  X=.600,  Y=.227,  X=.650,  Y=.227
TEXT,     TXT10,  X=.670,  Y=.215, TEXT=LO1 Input
RFCOUPLER, RFC5, X1=.515, Y1=.220, X2=.540, Y2=.210, ROT=0, HIDEREF
LINE,       L25,  X=.515,  Y=.210,  X=.480,  Y=.210, HARROW
LINE,       L26,  X=.550,  Y=.227,  X=.500,  Y=.227,
                  X=.500,  Y=.459,  X=.412,  Y=.459
LINE,       L27,  X=.412,  Y=.459,  X=.350,  Y=.325,
                  X=.300,  Y=.325,  X=.300,  Y=.302
LINE,       L28,  X=.412,  Y=.459,  X=.350,  Y=.445,  
                  X=.300,  Y=.445,  X=.300,  Y=.422
LINE,       L29,  X=.412,  Y=.459,  X=.350,  Y=.477,
                  X=.300,  Y=.477,  X=.300,  Y=.500
LINE,       L30,  X=.412,  Y=.459,  X=.350,  Y=.593,
                  X=.300,  Y=.593,  X=.300,  Y=.620

# PCAL INPUT
AMP,        CAL, X1=.825, Y1=.484, X2=.775, Y2=.434, HIDEREF
LINE,       L31,  X=.825,  Y=.459,  X=.875,  Y=.459
TEXT,     TXT11,  X=.900,  Y=.444, TEXT=PCAL Input
LINE,       L32,  X=.775,  Y=.459,  X=.575,  Y=.459
RFCOUPLER, RFC5, X1=.660, Y1=.270, X2=.685, Y2=.260, ROT=0, HIDEREF
LINE,       L33,  X=.575,  Y=.459,  X=.610,  Y=.260, X=.660,  Y=.260
RFCOUPLER, RFC6, X1=.660, Y1=.295, X2=.685, Y2=.285, ROT=0, HIDEREF
LINE,       L34,  X=.575,  Y=.459,  X=.640,  Y=.285, X=.660,  Y=.285
RFCOUPLER, RFC7, X1=.660, Y1=.607, X2=.685, Y2=.597, ROT=0, HIDEREF
LINE,       L35,  X=.575,  Y=.459,  X=.640,  Y=.597, X=.660,  Y=.597
RFCOUPLER, RFC8, X1=.660, Y1=.632, X2=.685, Y2=.622, ROT=0, HIDEREF
LINE,       L36,  X=.575,  Y=.459,  X=.610,  Y=.622, X=.660,  Y=.622

BUTTON,  BTTN3,  TEXT=MORE, x1=.400, y1=.660, x2=.525, y2=.700, OUTLINED,
		 LINK=SCH1

# EXTernal CONTROL BOXES
FIELD,   C3,   FTYPE=STRING, NCHAR=8, OUTLINED,
	       TEXT=CTRL=MCB,  
               x1=.775, y1=.375, x2=.895, y2=.400
LINE,    L37,  X=.775, Y=.387, X=.712, Y=.387, 
               X=.712, Y=.304
FIELD,   C4,   FTYPE=STRING, NCHAR=8, OUTLINED,
	       TEXT=CTRL=MCB,  
               x1=.775, y1=.510, x2=.895, y2=.535
LINE,    L38,  X=.775, Y=.522, X=.712, Y=.522, 
               X=.712, Y=.613
FIELD,   C6,   FTYPE=STRING, NCHAR=8, OUTLINED,
               TEXT=CTRL=MCB,
               x1=.150, y1=.445, x2=.270, y2=.470
LINE,    L39,   X=.210,  Y=.445,  X=.210,  Y=.365
LINE,    L40,   X=.210,  Y=.470,  X=.210,  Y=.560


#
# Schematic 3
#

SCHEMATIC,SCH3, TITLE=????, WIDTH=.976, HEIGHT=.7
TEXT,    TXT0, TEXT=40-52 GHz RECEIVER,   X=.487, Y=.011
LINE,    L0,   X=0.0, Y=.020, X=.976, Y=.020

FIELD,   F2,   FTYPE=STRING, NCHAR=25, OUTLINED, INVERTIBLE,
	       TEXT=Return, x1=.025, y1=.125, x2=.125, y2=.150, 
               LINK=PREVIOUS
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