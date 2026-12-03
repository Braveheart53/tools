#
# File: ANALOG.SCH
#
# A Schematic file for the GBT ANALOG FILTER RACK control panel under "M.EXE"
#
#
# 6/3/97 K.FINN
#
#

################################################################################
#
# Schematic 1   - ANALOG FILTER RACK MAIN MENU
#
# This panel is intentionally designed to look like the actual rack itself
# to make the interface more understandable.  See 5/8/97 memo from W. Grammer
# on "GBT Analog Filter Rack Programming Model" for original diagrams.
# The user can click on any part of the rack to monitor or control the 
# equipment that is represented.  Equipment that cannot be monitored or 
# controlled ( such as the 10 MHz and 500 MHz buffers ) is not represented
# on the schematic.
#
################################################################################

SCHEMATIC, SCH1, TITLE=Analog Filter Rack Main Menu, WIDTH=.976, HEIGHT=.713

#
# title and use information
#

TEXT, TXT0, TEXT=ANALOG FILTER RACK MAIN MENU, X=.487, Y=.021
TEXT, TXT1, TEXT=[ click on device to monitor or control ], X=.475, Y=.049

#
# draw upper half of filter rack.
#

# first, draw the six boxes that link to control and monitor functions

BOX, B0, X1=.075, Y1=.060, X2=.400, Y2=.155, HIDEREF, LINK=SCH2
BOX, B1, X1=.075, Y1=.155, X2=.400, Y2=.250, HIDEREF, LINK=SCH3
BOX, B2, X1=.075, Y1=.250, X2=.400, Y2=.345, HIDEREF, LINK=SCH4
BOX, B3, X1=.075, Y1=.345, X2=.400, Y2=.440, HIDEREF, LINK=SCH5
BOX, B4, X1=.075, Y1=.440, X2=.400, Y2=.535, HIDEREF, LINK=SCH6
BOX, B5, X1=.075, Y1=.535, X2=.400, Y2=.630, HIDEREF, LINK=SCH7

# double the outside lines for emphasis

LINE, L0, X=.076, Y=.060, X=.076, Y=.630
LINE, L1, X=.402, Y=.060, X=.402, Y=.630
LINE, L2, X=.075, Y=.061, X=.400, Y=.061

# draw dotted lines to indicate continuation from upper half to lower half

LINE, L3, X=.075, Y=.630, X=.075, Y=.660, PATTERN=0x7777
LINE, L4, X=.400, Y=.630, X=.400, Y=.660, PATTERN=0x7777

# draw dotted lines which divide the link boxes into devices

LINE, L5, X=.075, Y=.108, X=.400, Y=.108, PATTERN=0x5555
LINE, L6, X=.238, Y=.155, X=.238, Y=.250, PATTERN=0x5555
LINE, L7, X=.075, Y=.298, X=.400, Y=.298, PATTERN=0x5555
LINE, L8, X=.075, Y=.393, X=.400, Y=.393, PATTERN=0x5555
LINE, L9, X=.075, Y=.488, X=.400, Y=.488, PATTERN=0x5555
LINE, L10, X=.075, Y=.583, X=.400, Y=.583, PATTERN=0x5555

#
# draw lower part of filter rack
#

# first, draw eight link boxes to control and monitor functions

BOX, B6, X1=.575, Y1=.090, X2=.900, Y2=.161, HIDEREF, LINK=SCH9
BOX, B7, X1=.575, Y1=.161, X2=.900, Y2=.233, HIDEREF, LINK=SCH10
BOX, B8, X1=.575, Y1=.233, X2=.900, Y2=.304, HIDEREF, LINK=SCH11
BOX, B9, X1=.575, Y1=.304, X2=.900, Y2=.375, HIDEREF, LINK=SCH12
BOX, B10, X1=.575, Y1=.375, X2=.900, Y2=.446, HIDEREF, LINK=SCH13
BOX, B11, X1=.575, Y1=.446, X2=.900, Y2=.518, HIDEREF, LINK=SCH14
BOX, B12, X1=.575, Y1=.518, X2=.900, Y2=.589, HIDEREF, LINK=SCH15
BOX, B13, X1=.575, Y1=.589, X2=.900, Y2=.660, HIDEREF, LINK=SCH16

# add double lines around the outside for emphasis

LINE, L11, X=.576, Y=.090, X=.576, Y=.660
LINE, L12, X=.901, Y=.090, X=.901, Y=.660
LINE, L13, X=.575, Y=.662, X=.900, Y=.662

# draw lines indicating connection to the first half

LINE, L14, X=.575, Y=.060, X=.575, Y=.090, PATTERN=0x7777
LINE, L15, X=.900, Y=.060, X=.900, Y=.090, PATTERN=0x7777

# divide each link box into two devices

LINE, L16, X=.575, Y=.126, X=.900, Y=.126, PATTERN=0x5555
LINE, L17, X=.575, Y=.197, X=.900, Y=.197, PATTERN=0x5555
LINE, L18, X=.575, Y=.269, X=.900, Y=.269, PATTERN=0x5555
LINE, L19, X=.575, Y=.340, X=.900, Y=.340, PATTERN=0x5555
LINE, L20, X=.575, Y=.411, X=.900, Y=.411, PATTERN=0x5555
LINE, L21, X=.575, Y=.482, X=.900, Y=.482, PATTERN=0x5555
LINE, L22, X=.575, Y=.554, X=.900, Y=.554, PATTERN=0x5555
LINE, L23, X=.575, Y=.625, X=.900, Y=.625, PATTERN=0x5555

#
# now add text to the boxes describing their function
#

# Power Supplies A and B

TEXT, TXT2, TEXT=Power Supply A, X=.168, Y=.070
TEXT, TXT3, TEXT=4PS1, X=.375, Y=.100

TEXT, TXT4, TEXT=Power Supply B, X=.168, Y=.118
TEXT, TXT5, TEXT=4PS2, X=.375, Y=.148

# LO Reference Receiver and Laser/Detector

TEXT, TXT6, TEXT=LO Reference, X=.155, Y=.166
TEXT, TXT7, TEXT=Receiver, X=.130, Y=.186
TEXT, TXT8, TEXT=4A1, X=.219, Y=.241

TEXT, TXT9, TEXT=Laser/, X=.281, Y=.166
TEXT, TXT10, TEXT=Detector, X=.293, Y=.186
TEXT, TXT11, TEXT=4A2, X=.378, Y=.241

# 1.6 GHz Sampler Filter Modules ( 8 total, on 4 link boxes )

TEXT, TXT12, TEXT=Sampler/Filter 1, X=.180, Y=.260
TEXT, TXT13, TEXT=4SG1, X=.372, Y=.290

TEXT, TXT14, TEXT=Sampler/Filter 2, X=.180, Y=.308
TEXT, TXT15, TEXT=4SG2, X=.372, Y=.338

TEXT, TXT16, TEXT=Sampler/Filter 3, X=.180, Y=.356
TEXT, TXT17, TEXT=4SG3, X=.372, Y=.386

TEXT, TXT18, TEXT=Sampler/Filter 4, X=.180, Y=.404
TEXT, TXT19, TEXT=4SG4, X=.372, Y=.434

TEXT, TXT20, TEXT=Sampler/Filter 5, X=.180, Y=.452
TEXT, TXT21, TEXT=4SG5, X=.372, Y=.482

TEXT, TXT22, TEXT=Sampler/Filter 6, X=.180, Y=.500
TEXT, TXT23, TEXT=4SG6, X=.372, Y=.530

TEXT, TXT24, TEXT=Sampler/Filter 7, X=.180, Y=.546
TEXT, TXT25, TEXT=4SG7, X=.372, Y=.576

TEXT, TXT26, TEXT=Sampler/Filter 8, X=.180, Y=.593
TEXT, TXT27, TEXT=4SG8, X=.372, Y=.623

# 100 MHz Converter/Filter Modules ( 16, on 8 link boxes )

TEXT, TXT28, TEXT=Converter/Filter 1, X=.691, Y=.100
TEXT, TXT29, TEXT=4CF1, X=.875, Y=.118

TEXT, TXT30, TEXT=Converter/Filter 2, X=.691, Y=.136
TEXT, TXT31, TEXT=4CF2, X=.875, Y=.154

TEXT, TXT32, TEXT=Converter/Filter 3, X=.691, Y=.172
TEXT, TXT33, TEXT=4CF3, X=.875, Y=.190

TEXT, TXT34, TEXT=Converter/Filter 4, X=.691, Y=.208
TEXT, TXT35, TEXT=4CF4, X=.875, Y=.226

TEXT, TXT36, TEXT=Converter/Filter 5, X=.691, Y=.244
TEXT, TXT37, TEXT=4CF5, X=.875, Y=.262

TEXT, TXT38, TEXT=Converter/Filter 6, X=.691, Y=.279
TEXT, TXT39, TEXT=4CF6, X=.875, Y=.297

TEXT, TXT40, TEXT=Converter/Filter 7, X=.691, Y=.314
TEXT, TXT41, TEXT=4CF7, X=.875, Y=.332

TEXT, TXT42, TEXT=Converter/Filter 8, X=.691, Y=.350
TEXT, TXT43, TEXT=4CF8, X=.875, Y=.368

TEXT, TXT44, TEXT=Converter/Filter 9, X=.691, Y=.385
TEXT, TXT45, TEXT=4CF9, X=.875, Y=.403

TEXT, TXT46, TEXT=Converter/Filter 10, X=.698, Y=.421
TEXT, TXT47, TEXT=4CF10, X=.869, Y=.439

TEXT, TXT48, TEXT=Converter/Filter 11, X=.698, Y=.457
TEXT, TXT49, TEXT=4CF11, X=.869, Y=.474

TEXT, TXT50, TEXT=Converter/Filter 12, X=.698, Y=.493
TEXT, TXT51, TEXT=4CF12, X=.869, Y=.511

TEXT, TXT52, TEXT=Converter/Filter 13, X=.698, Y=.529
TEXT, TXT53, TEXT=4CF13, X=.869, Y=.547

TEXT, TXT54, TEXT=Converter/Filter 14, X=.698, Y=.565
TEXT, TXT55, TEXT=4CF14, X=.869, Y=.581

TEXT, TXT56, TEXT=Converter/Filter 15, X=.698, Y=.600
TEXT, TXT57, TEXT=4CF15, X=.869, Y=.617

TEXT, TXT58, TEXT=Converter/Filter 16, X=.698, Y=.636
TEXT, TXT59, TEXT=4CF16, X=.869, Y=.653


################################################################################
#
# Schematic 2   - Power Supplies A and B monitor and control
#
# This schematic shows the two power supplies, their readouts, and allows the
# user to activate/deactivate device polling, or to request a readout update.
#
################################################################################

SCHEMATIC, SCH2, TITLE=Analog Filter Rack Power Supply, WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT60, TEXT=ANALOG FILTER RACK POWER SUPPLY, X=.480, Y=.021

#
# Overall Schematic
#

# first, draw a box for the power supplies

BOX, B14, X1=.075, Y1=.060, X2=.620, Y2=.660, HIDEREF

# next, divide the box into two parts 

LINE, L24, X=.075, Y=.360, X=.620, Y=.360, PATTERN=0x5555

# now draw a box for the polling control

BOX, B15, X1=.620, Y1=.060, X2=.900, Y2=.560, HIDEREF

# now draw and label a box for "Return to Main Menu"

BOX, B16, X1=.640, Y1=.580, X2=.795, Y2=.640, HIDEREF, LINK=SCH1
TEXT, TXT61, TEXT=Return to, X=.720, Y=.600
TEXT, TXT62, TEXT=Main Menu, X=.720, Y=.620

#
# Power Supply A readouts
#

# First, the text

TEXT, TXT63, TEXT=Power Supply A, X=.200, Y=.100
TEXT, TXT64, TEXT=4PS1, X=.590, Y=.347

TEXT, TXT65, TEXT=+15 V Supply:, X=.250, Y=.150
TEXT, TXT66, TEXT=-15 V Supply:, X=.250, Y=.200
TEXT, TXT67, TEXT= +5 V Supply:, X=.250, Y=.250

# Now the readout fields

FIELD, FIELD0, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.350, Y1=.137, X2=.425, Y2=.163, HIDEREF

FIELD, FIELD1, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.350, Y1=.187, X2=.425, Y2=.213, HIDEREF

FIELD, FIELD2, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.350, Y1=.237, X2=.425, Y2=.263, HIDEREF

# Now the units

TEXT, TXT68, TEXT=Volts, X=.470, Y=.150
TEXT, TXT69, TEXT=Volts, X=.470, Y=.200
TEXT, TXT70, TEXT=Volts, X=.470, Y=.250

#
# Power Supply B readouts
#

# First, the text

TEXT, TXT71, TEXT=Power Supply B, X=.200, Y=.405
TEXT, TXT72, TEXT=4PS2, X=.590, Y=.650

TEXT, TXT73, TEXT= -5 V Supply:, X=.250, Y=.455
TEXT, TXT74, TEXT=+15 V Supply:, X=.250, Y=.505

# Now the readout fields

FIELD, FIELD3, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.350, Y1=.442, X2=.425, Y2=.468, HIDEREF

FIELD, FIELD4, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.350, Y1=.492, X2=.425, Y2=.518, HIDEREF

# Now the units

TEXT, TXT75, TEXT=Volts, X=.470, Y=.455
TEXT, TXT76, TEXT=Volts, X=.470, Y=.505

#
# Polling Control Buttons
#

# first a title

TEXT, TXT77, TEXT=Polling Control, X=.760, Y=.100

BUTTON, BTTN0, TEXT=Poll Off, TOGGLE, OUTLINED,
        X1=.690, Y1=.150, X2=.830, Y2=.200

BUTTON, BTTN1, TEXT=Update, OUTLINED,
        X1=.690, Y1=.250, X2=.830, Y2=.300

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.690, Y1=.350, X2=.830, Y2=.400


################################################################################
#
# Schematic 3   - LO Reference Receiver and Laser/Detector monitor and control
#
# This schematic shows LO Reference Receiver signals LOCK and 1PPS as well as
# the LASER POWER indicator.  The user can enable/disable polling or request
# an update readout for those signals.
#
################################################################################

# *** NOTE - IMPORTANT ***
# Don't reformat the following line or you will hose the "Return to Main Menu"
# box from schematic 3.  You have been warned.

SCHEMATIC, SCH3, TITLE=Analog Filter Rack LO Reference Receiver and Laser/Detector, WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT78, TEXT=ANALOG FILTER RACK LO REFERENCE RECEIVER AND LASER/DETECTOR,
         X=.480, Y=.021

#
# Basic schematic
#

# draw the outside box and the dotted line down the middle
# also draw polling control box

BOX, B17, X1=.075, Y1=.060, X2=.900, Y2=.460, HIDEREF
BOX, B18, X1=.075, Y1=.460, X2=.320, Y2=.660, HIDEREF

LINE, L25, X=.488, Y=.060, X=.488, Y=.460, PATTERN=0x5555

# draw the "Return to Main Menu" button

BOX, B19, X1=.640, Y1=.580, X2=.795, Y2=.640, HIDEREF, LINK=SCH1
TEXT, TXT79, TEXT=Return to, X=.720, Y=.600
TEXT, TXT80, TEXT=Main Menu, X=.720, Y=.620

#
# LO Reference Receiver 
#

# First, some text

TEXT, TXT81, TEXT=LO Reference Receiver, X=.242, Y=.100
TEXT, TXT82, TEXT=4A1, X=.470, Y=.451

TEXT, TXT83, TEXT=Lock Status:, X=.200, Y=.200
TEXT, TXT84, TEXT=1PPS Status:, X=.200, Y=.250

# now the information fields for Lock and 1PPS

FIELD, FIELD5, FTYPE=STRING, NCHAR=8, OUTLINED, 3D,
       X1=.290, Y1=.180, X2=.400, Y2=.220, HIDEREF

# now a 1PPS Enable button
# numbering slightly out of order here

BUTTON, PPS_CONTROL, TEXT=DISABLED, OUTLINED,
       X1=.290, Y1=.230, X2=.400, Y2=.270

#
# LO Laser/Detector
#

# first, some text

TEXT, TXT85, TEXT=LO Reference Laser/Detector, X=.688, Y=.100
TEXT, TXT86, TEXT=4A2, X=.880, Y=.451

TEXT, TXT87, TEXT=Laser Status:, X=.615, Y=.200

# Laser status - NORMAL or FAULT

FIELD, FIELD6, FTYPE=STRING, NCHAR=6, OUTLINED, 3D,
       X1=.700, Y1=.180, X2=.830, Y2=.220, HIDEREF

#
# Polling control
#

# first some text

TEXT, TXT88, TEXT=Polling Control, X=.200, Y=.485

# now polling control buttons

BUTTON, BTTN2, TEXT=Poll Off, TOGGLE, OUTLINED,
        X1=.128, Y1=.515, X2=.268, Y2=.565

BUTTON, BTTN3, TEXT=Update, OUTLINED,
        X1=.128, Y1=.585, X2=.268, Y2=.635

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.328, Y1=.515, X2=.468, Y2=.565

################################################################################
#
# Schematic 4 - 1.6 GHz Sampler/Filter 1 and 2
#
# This schematic shows samplers 1 and 2.  The user can choose one of four
# inputs and can choose one of four filters.  The user can also read the total
# analog power generated.  The user can enable/disable polling, and can request
# an update on the total power as well as control register readback.  The user
# can also select from four options to go to from this menu.  They will be
# Return to Main Menu, Samplers 3 & 4, Samplers 5 & 6, and Samplers 7 & 8.
#
################################################################################

SCHEMATIC, SCH4, TITLE=Analog Filter Rack Sampler/Filter Modules 1 & 2,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT89, TEXT=ANALOG FILTER RACK SAMPLER/FILTER MODULES 1 AND 2,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B20, X1=.075, Y1=.060, X2=.900, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L26, X=.695, Y=.060, X=.695, Y=.660
LINE, L27, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L28, X=.696, Y=.360, X=.900, Y=.360

#
# Sampler/Filter 1
#

# Title

TEXT, TXT90, TEXT=1.6 GHz Sampler/Filter Module 1, X=.290, Y=.080
TEXT, TXT91, TEXT=4SG1, X=.670, Y=.350

# SP4T Input Selection Switch

SPNTSW, S0, NTHROWS=4, X1=.125, Y2=.185, X2=.145, Y1=.235, ROT=180, HIDEREF

LINE, L29, X=.105, Y=.185, X=.120, Y=.185
LINE, L30, X=.105, Y=.202, X=.120, Y=.202
LINE, L31, X=.105, Y=.218, X=.120, Y=.218
LINE, L32, X=.105, Y=.235, X=.120, Y=.235

TEXT, TXT92, TEXT=Input, X=.118, Y=.150
TEXT, TXT93, TEXT=Select, X=.118, Y=.165

TEXT, TXT94, TEXT=J1, X=.095, Y=.185
TEXT, TXT95, TEXT=J2, X=.095, Y=.202
TEXT, TXT96, TEXT=J3, X=.095, Y=.218
TEXT, TXT97, TEXT=J4, X=.095, Y=.235

# Amplifier

LINE, L33, X=.150, Y=.210, X=.170, Y=.210

AMP, A0, X1=.170, Y1=.190, X2=.210, Y2=.230, HIDEREF

LINE, L34, X=.210, Y=.210, X=.218, Y=.210

# Filter Select

BOX, B21, X1=.218, Y1=.158, X2=.406, Y2=.262, HIDEREF

BUTTON, BTTN4, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.160, X2=.405, Y2=.185
BUTTON, BTTN5, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.185, X2=.405, Y2=.210
BUTTON, BTTN6, TEXT=Spare, X1=.220, Y1=.210, X2=.405, Y2=.235
BUTTON, BTTN7, TEXT=External BPF, X1=.220, Y1=.235, X2=.405, Y2=.260

TEXT, TXT98, TEXT=Filter Select, x=.312, y=.150

# Amplifier

LINE, L35, X=.406, Y=.210, X=.426, Y=.210

AMP, A1, X1=.426, Y1=.190, X2=.466, Y2=.230, HIDEREF

LINE, L36, X=.466, Y=.210, X=.476, Y=.210

# Output Signal and Splitter

LINE, L37, X=.476, Y=.210, X=.496, Y=.210
LINE, L38, X=.496, Y=.210, X=.660, Y=.210
LINE, L39, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT99, TEXT=Output, X=.656, Y=.195

BOX, B22, X1=.491, Y1=.205, X2=.591, Y2=.225, HIDEREF

LINE, L40, X=.505, Y=.213, X=.515, Y=.213
LINE, L41, X=.515, Y=.213, X=.515, Y=.283

# Diode

LINE, L42, X=.515, Y=.283, X=.520, Y=.283
AMP, A2, X1=.520, Y1=.268, X2=.545, Y2=.298, HIDEREF
LINE, L43, X=.545, Y=.268, X=.545, Y=.298
LINE, L44, X=.545, Y=.283, X=.550, Y=.283

# Output Power readout

FIELD, FIELD8, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.268, X2=.625, Y2=.298

TEXT, TXT100, TEXT=Total Power, X=.595, Y=.313
TEXT, TXT101, TEXT=Volts, X=.660, Y=.282

#
# Sampler/Filter 2
#

# Title

TEXT, TXT102, TEXT=1.6 GHz Sampler/Filter Module 2, X=.290, Y=.380
TEXT, TXT103, TEXT=4SG2, X=.670, Y=.650

# SP4T Input Selection Switch

SPNTSW, S1, NTHROWS=4, X1=.125, Y2=.485, X2=.145, Y1=.535, ROT=180, HIDEREF

LINE, L45, X=.105, Y=.485, X=.120, Y=.485
LINE, L46, X=.105, Y=.502, X=.120, Y=.502
LINE, L47, X=.105, Y=.518, X=.120, Y=.518
LINE, L48, X=.105, Y=.535, X=.120, Y=.535

TEXT, TXT104, TEXT=Input, X=.118, Y=.450
TEXT, TXT105, TEXT=Select, X=.118, Y=.465

TEXT, TXT106, TEXT=J1, X=.095, Y=.485
TEXT, TXT107, TEXT=J2, X=.095, Y=.502
TEXT, TXT108, TEXT=J3, X=.095, Y=.518
TEXT, TXT109, TEXT=J4, X=.095, Y=.535

# Amplifier

LINE, L49, X=.150, Y=.510, X=.170, Y=.510

AMP, A3, X1=.170, Y1=.490, X2=.210, Y2=.530, HIDEREF

LINE, L50, X=.210, Y=.510, X=.218, Y=.510

# Filter Select

BOX, B23, X1=.218, Y1=.458, X2=.406, Y2=.562, HIDEREF

BUTTON, BTTN8, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.460, X2=.405, Y2=.485
BUTTON, BTTN9, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.485, X2=.405, Y2=.510
BUTTON, BTTN10, TEXT=Spare, X1=.220, Y1=.510, X2=.405, Y2=.535
BUTTON, BTTN11, TEXT=External BPF, X1=.220, Y1=.535, X2=.405, Y2=.560

TEXT, TXT110, TEXT=Filter Select, x=.312, y=.450

# Amplifier

LINE, L51, X=.406, Y=.510, X=.426, Y=.510

AMP, A4, X1=.426, Y1=.490, X2=.466, Y2=.530, HIDEREF

LINE, L52, X=.466, Y=.510, X=.476, Y=.510

# Output Signal and Splitter

LINE, L53, X=.476, Y=.510, X=.496, Y=.510
LINE, L54, X=.496, Y=.510, X=.660, Y=.510
LINE, L55, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT111, TEXT=Output, X=.656, Y=.495

BOX, B24, X1=.491, Y1=.505, X2=.591, Y2=.525, HIDEREF

LINE, L56, X=.505, Y=.513, X=.515, Y=.513
LINE, L57, X=.515, Y=.513, X=.515, Y=.583

# Diode

LINE, L58, X=.515, Y=.583, X=.520, Y=.583
AMP, A5, X1=.520, Y1=.568, X2=.545, Y2=.598, HIDEREF
LINE, L59, X=.545, Y=.568, X=.545, Y=.598
LINE, L60, X=.545, Y=.583, X=.550, Y=.583

# Output Power readout

FIELD, FIELD9, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.568, X2=.625, Y2=.598

TEXT, TXT112, TEXT=Total Power, X=.595, Y=.613
TEXT, TXT113, TEXT=Volts, X=.660, Y=.582

#
# Links to other schematics
#

# Link to main menu

BOX, B25, X1=.705, Y1=.600, X2=.890, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT114, TEXT=Return to, X=.797, Y=.615
TEXT, TXT115, TEXT=Main Menu, X=.797, Y=.635

# Link to sampler/filter 3 & 4

BOX, B26, X1=.705, Y1=.370, X2=.890, Y2=.420, LINK=SCH5, HIDEREF

TEXT, TXT116, TEXT=Sampler/Filter, X=.797, Y=.385
TEXT, TXT117, TEXT=Modules 3 & 4, X=.797, Y=.405

# Link to sampler/filter 5 & 6

BOX, B27, X1=.705, Y1=.447, X2=.890, Y2=.497, LINK=SCH6, HIDEREF

TEXT, TXT118, TEXT=Sampler/Filter, X=.797, Y=.462
TEXT, TXT119, TEXT=Modules 5 & 6, X=.797, Y=.482

# Link to sampler/filter 7 & 8

BOX, B28, X1=.705, Y1=.524, X2=.890, Y2=.574, LINK=SCH7, HIDEREF
TEXT, TXT120, TEXT=Sampler/Filter, X=.797, Y=.539
TEXT, TXT121, TEXT=Modules 7 & 8, X=.797, Y=.559

#
# Polling Control Buttons
#

# first a title

TEXT, TXT122, TEXT=Polling Control, X=.798, Y=.100

# Polling control

BUTTON, BTTN12, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.728, y1=.125, x2=.868, y2=.175

BUTTON, BTTN13, TEXT=Update, OUTLINED,
        x1=.728, y1=.200, x2=.868, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        x1=.728, y1=.275, x2=.868, y2=.325

################################################################################
#
# Schematic 5 - 1.6 GHz Sampler/Filter 3 and 4
#
# This schematic shows samplers 3 and 4.  The user can choose one of four
# inputs and can choose one of four filters.  The user can also read the total
# analog power generated.  The user can enable/disable polling, and can request
# an update on the total power as well as control register readback.  The user
# can also select from four options to go to from this menu.  They will be
# Return to Main Menu, Samplers 1 & 2, Samplers 5 & 6, and Samplers 7 & 8.
#
################################################################################

SCHEMATIC, SCH5, TITLE=Analog Filter Rack Sampler/Filter Modules 3 & 4,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT123, TEXT=ANALOG FILTER RACK SAMPLER/FILTER MODULES 3 AND 4,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B29, X1=.075, Y1=.060, X2=.900, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L61, X=.695, Y=.060, X=.695, Y=.660
LINE, L62, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L63, X=.696, Y=.360, X=.900, Y=.360

#
# Sampler/Filter 3
#

# Title

TEXT, TXT124, TEXT=1.6 GHz Sampler/Filter Module 3, X=.290, Y=.080
TEXT, TXT125, TEXT=4SG3, X=.670, Y=.350

# SP4T Input Selection Switch

SPNTSW, S2, NTHROWS=4, X1=.125, Y2=.185, X2=.145, Y1=.235, ROT=180, HIDEREF

LINE, L64, X=.105, Y=.185, X=.120, Y=.185
LINE, L65, X=.105, Y=.202, X=.120, Y=.202
LINE, L66, X=.105, Y=.218, X=.120, Y=.218
LINE, L67, X=.105, Y=.235, X=.120, Y=.235

TEXT, TXT126, TEXT=Input, X=.118, Y=.150
TEXT, TXT127, TEXT=Select, X=.118, Y=.165

TEXT, TXT128, TEXT=J1, X=.095, Y=.185
TEXT, TXT129, TEXT=J2, X=.095, Y=.202
TEXT, TXT130, TEXT=J3, X=.095, Y=.218
TEXT, TXT131, TEXT=J4, X=.095, Y=.235

# Amplifier

LINE, L68, X=.150, Y=.210, X=.170, Y=.210

AMP, A6, X1=.170, Y1=.190, X2=.210, Y2=.230, HIDEREF

LINE, L69, X=.210, Y=.210, X=.218, Y=.210

# Filter Select

BOX, B30, X1=.218, Y1=.158, X2=.406, Y2=.262, HIDEREF

BUTTON, BTTN14, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.160, X2=.405, Y2=.185
BUTTON, BTTN15, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.185, X2=.405, Y2=.210
BUTTON, BTTN16, TEXT=Spare, X1=.220, Y1=.210, X2=.405, Y2=.235
BUTTON, BTTN17, TEXT=External BPF, X1=.220, Y1=.235, X2=.405, Y2=.260

TEXT, TXT132, TEXT=Filter Select, x=.312, y=.150

# Amplifier

LINE, L70, X=.406, Y=.210, X=.426, Y=.210

AMP, A7, X1=.426, Y1=.190, X2=.466, Y2=.230, HIDEREF

LINE, L71, X=.466, Y=.210, X=.476, Y=.210

# Output Signal and Splitter

LINE, L72, X=.476, Y=.210, X=.496, Y=.210
LINE, L73, X=.496, Y=.210, X=.660, Y=.210
LINE, L74, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT133, TEXT=Output, X=.656, Y=.195

BOX, B31, X1=.491, Y1=.205, X2=.591, Y2=.225, HIDEREF

LINE, L75, X=.505, Y=.213, X=.515, Y=.213
LINE, L76, X=.515, Y=.213, X=.515, Y=.283

# Diode

LINE, L77, X=.515, Y=.283, X=.520, Y=.283
AMP, A8, X1=.520, Y1=.268, X2=.545, Y2=.298, HIDEREF
LINE, L78, X=.545, Y=.268, X=.545, Y=.298
LINE, L79, X=.545, Y=.283, X=.550, Y=.283

# Output Power readout

FIELD, FIELD10, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.268, X2=.625, Y2=.298

TEXT, TXT134, TEXT=Total Power, X=.595, Y=.313
TEXT, TXT135, TEXT=Volts, X=.660, Y=.282

#
# Sampler/Filter 4
#

# Title

TEXT, TXT136, TEXT=1.6 GHz Sampler/Filter Module 4, X=.290, Y=.380
TEXT, TXT137, TEXT=4SG4, X=.670, Y=.650

# SP4T Input Selection Switch

SPNTSW, S3, NTHROWS=4, X1=.125, Y2=.485, X2=.145, Y1=.535, ROT=180, HIDEREF

LINE, L80, X=.105, Y=.485, X=.120, Y=.485
LINE, L81, X=.105, Y=.502, X=.120, Y=.502
LINE, L82, X=.105, Y=.518, X=.120, Y=.518
LINE, L83, X=.105, Y=.535, X=.120, Y=.535

TEXT, TXT138, TEXT=Input, X=.118, Y=.450
TEXT, TXT139, TEXT=Select, X=.118, Y=.465

TEXT, TXT140, TEXT=J1, X=.095, Y=.485
TEXT, TXT141, TEXT=J2, X=.095, Y=.502
TEXT, TXT142, TEXT=J3, X=.095, Y=.518
TEXT, TXT143, TEXT=J4, X=.095, Y=.535

# Amplifier

LINE, L84, X=.150, Y=.510, X=.170, Y=.510

AMP, A9, X1=.170, Y1=.490, X2=.210, Y2=.530, HIDEREF

LINE, L85, X=.210, Y=.510, X=.218, Y=.510

# Filter Select

BOX, B32, X1=.218, Y1=.458, X2=.406, Y2=.562, HIDEREF

BUTTON, BTTN18, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.460, X2=.405, Y2=.485
BUTTON, BTTN19, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.485, X2=.405, Y2=.510
BUTTON, BTTN20, TEXT=Spare, X1=.220, Y1=.510, X2=.405, Y2=.535
BUTTON, BTTN21, TEXT=External BPF, X1=.220, Y1=.535, X2=.405, Y2=.560

TEXT, TXT144, TEXT=Filter Select, x=.312, y=.450

# Amplifier

LINE, L86, X=.406, Y=.510, X=.426, Y=.510

AMP, A10, X1=.426, Y1=.490, X2=.466, Y2=.530, HIDEREF

LINE, L87, X=.466, Y=.510, X=.476, Y=.510

# Output Signal and Splitter

LINE, L88, X=.476, Y=.510, X=.496, Y=.510
LINE, L89, X=.496, Y=.510, X=.660, Y=.510
LINE, L90, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT145, TEXT=Output, X=.656, Y=.495

BOX, B33, X1=.491, Y1=.505, X2=.591, Y2=.525, HIDEREF

LINE, L91, X=.505, Y=.513, X=.515, Y=.513
LINE, L92, X=.515, Y=.513, X=.515, Y=.583

# Diode

LINE, L93, X=.515, Y=.583, X=.520, Y=.583
AMP, A11, X1=.520, Y1=.568, X2=.545, Y2=.598, HIDEREF
LINE, L94, X=.545, Y=.568, X=.545, Y=.598
LINE, L95, X=.545, Y=.583, X=.550, Y=.583

# Output Power readout

FIELD, FIELD11, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.568, X2=.625, Y2=.598

TEXT, TXT146, TEXT=Total Power, X=.595, Y=.613
TEXT, TXT147, TEXT=Volts, X=.660, Y=.582

#
# Links to other schematics
#

# Link to sampler/filter 1 & 2

BOX, B34, X1=.705, Y1=.370, X2=.890, Y2=.420, LINK=SCH4, HIDEREF

TEXT, TXT148, TEXT=Sampler/Filter, X=.797, Y=.385
TEXT, TXT149, TEXT=Modules 1 & 2, X=.797, Y=.405

# Link to sampler/filter 5 & 6

BOX, B35, X1=.705, Y1=.447, X2=.890, Y2=.497, LINK=SCH6, HIDEREF

TEXT, TXT150, TEXT=Sampler/Filter, X=.797, Y=.462
TEXT, TXT151, TEXT=Modules 5 & 6, X=.797, Y=.482

# Link to sampler/filter 7 & 8

BOX, B36, X1=.705, Y1=.524, X2=.890, Y2=.574, LINK=SCH7, HIDEREF
TEXT, TXT152, TEXT=Sampler/Filter, X=.797, Y=.539
TEXT, TXT153, TEXT=Modules 7 & 8, X=.797, Y=.559

# Link to main menu

BOX, B37, X1=.705, Y1=.600, X2=.890, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT154, TEXT=Return to, X=.797, Y=.615
TEXT, TXT155, TEXT=Main Menu, X=.797, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT156, TEXT=Polling Control, X=.798, Y=.100

# Polling control

BUTTON, BTTN22, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.728, y1=.125, x2=.868, y2=.175

BUTTON, BTTN23, TEXT=Update, OUTLINED,
        x1=.728, y1=.200, x2=.868, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.728, Y1=.275, X2=.868, Y2=.325


################################################################################
#
# Schematic 6 - 1.6 GHz Sampler/Filter 5 and 6
#
# This schematic shows samplers 5 and 6.  The user can choose one of four
# inputs and can choose one of four filters.  The user can also read the total
# analog power generated.  The user can enable/disable polling, and can request
# an update on the total power as well as control register readback.  The user
# can also select from four options to go to from this menu.  They will be
# Return to Main Menu, Samplers 1 & 2, Samplers 3 & 4, and Samplers 7 & 8.
#
################################################################################

SCHEMATIC, SCH6, TITLE=Analog Filter Rack Sampler/Filter Modules 5 & 6,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT157, TEXT=ANALOG FILTER RACK SAMPLER/FILTER MODULES 5 AND 6,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B38, X1=.075, Y1=.060, X2=.900, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L96, X=.695, Y=.060, X=.695, Y=.660
LINE, L97, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L98, X=.696, Y=.360, X=.900, Y=.360

#
# Sampler/Filter 5
#

# Title

TEXT, TXT158, TEXT=1.6 GHz Sampler/Filter Module 5, X=.290, Y=.080
TEXT, TXT159, TEXT=4SG5, X=.670, Y=.350

# SP4T Input Selection Switch

SPNTSW, S4, NTHROWS=4, X1=.125, Y2=.185, X2=.145, Y1=.235, ROT=180, HIDEREF

LINE, L99, X=.105, Y=.185, X=.120, Y=.185
LINE, L100, X=.105, Y=.202, X=.120, Y=.202
LINE, L101, X=.105, Y=.218, X=.120, Y=.218
LINE, L102, X=.105, Y=.235, X=.120, Y=.235

TEXT, TXT160, TEXT=Input, X=.118, Y=.150
TEXT, TXT161, TEXT=Select, X=.118, Y=.165

TEXT, TXT162, TEXT=J1, X=.095, Y=.185
TEXT, TXT163, TEXT=J2, X=.095, Y=.202
TEXT, TXT164, TEXT=J3, X=.095, Y=.218
TEXT, TXT165, TEXT=J4, X=.095, Y=.235

# Amplifier

LINE, L103, X=.150, Y=.210, X=.170, Y=.210

AMP, A12, X1=.170, Y1=.190, X2=.210, Y2=.230, HIDEREF

LINE, L104, X=.210, Y=.210, X=.218, Y=.210

# Filter Select

BOX, B39, X1=.218, Y1=.158, X2=.406, Y2=.262, HIDEREF

BUTTON, BTTN24, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.160, X2=.405, Y2=.185
BUTTON, BTTN25, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.185, X2=.405, Y2=.210
BUTTON, BTTN26, TEXT=Spare, X1=.220, Y1=.210, X2=.405, Y2=.235
BUTTON, BTTN27, TEXT=External BPF, X1=.220, Y1=.235, X2=.405, Y2=.260

TEXT, TXT166, TEXT=Filter Select, x=.312, y=.150

# Amplifier

LINE, L105, X=.406, Y=.210, X=.426, Y=.210

AMP, A13, X1=.426, Y1=.190, X2=.466, Y2=.230, HIDEREF

LINE, L106, X=.466, Y=.210, X=.476, Y=.210

# Output Signal and Splitter

LINE, L107, X=.476, Y=.210, X=.496, Y=.210
LINE, L108, X=.496, Y=.210, X=.660, Y=.210
LINE, L109, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT167, TEXT=Output, X=.656, Y=.195

BOX, B40, X1=.491, Y1=.205, X2=.591, Y2=.225, HIDEREF

LINE, L110, X=.505, Y=.213, X=.515, Y=.213
LINE, L111, X=.515, Y=.213, X=.515, Y=.283

# Diode

LINE, L112, X=.515, Y=.283, X=.520, Y=.283
AMP, A14, X1=.520, Y1=.268, X2=.545, Y2=.298, HIDEREF
LINE, L113, X=.545, Y=.268, X=.545, Y=.298
LINE, L114, X=.545, Y=.283, X=.550, Y=.283

# Output Power readout

FIELD, FIELD12, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.268, X2=.625, Y2=.298

TEXT, TXT168, TEXT=Total Power, X=.595, Y=.313
TEXT, TXT169, TEXT=Volts, X=.660, Y=.282

#
# Sampler/Filter 6
#

# Title

TEXT, TXT170, TEXT=1.6 GHz Sampler/Filter Module 6, X=.290, Y=.380
TEXT, TXT171, TEXT=4SG6, X=.670, Y=.650

# SP4T Input Selection Switch

SPNTSW, S5, NTHROWS=4, X1=.125, Y2=.485, X2=.145, Y1=.535, ROT=180, HIDEREF

LINE, L115, X=.105, Y=.485, X=.120, Y=.485
LINE, L116, X=.105, Y=.502, X=.120, Y=.502
LINE, L117, X=.105, Y=.518, X=.120, Y=.518
LINE, L118, X=.105, Y=.535, X=.120, Y=.535

TEXT, TXT172, TEXT=Input, X=.118, Y=.450
TEXT, TXT173, TEXT=Select, X=.118, Y=.465

TEXT, TXT174, TEXT=J1, X=.095, Y=.485
TEXT, TXT175, TEXT=J2, X=.095, Y=.502
TEXT, TXT176, TEXT=J3, X=.095, Y=.518
TEXT, TXT177, TEXT=J4, X=.095, Y=.535

# Amplifier

LINE, L119, X=.150, Y=.510, X=.170, Y=.510

AMP, A15, X1=.170, Y1=.490, X2=.210, Y2=.530, HIDEREF

LINE, L120, X=.210, Y=.510, X=.218, Y=.510

# Filter Select

BOX, B41, X1=.218, Y1=.458, X2=.406, Y2=.562, HIDEREF

BUTTON, BTTN28, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.460, X2=.405, Y2=.485
BUTTON, BTTN29, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.485, X2=.405, Y2=.510
BUTTON, BTTN30, TEXT=Spare, X1=.220, Y1=.510, X2=.405, Y2=.535
BUTTON, BTTN31, TEXT=External BPF, X1=.220, Y1=.535, X2=.405, Y2=.560

TEXT, TXT178, TEXT=Filter Select, x=.312, y=.450

# Amplifier

LINE, L121, X=.406, Y=.510, X=.426, Y=.510

AMP, A16, X1=.426, Y1=.490, X2=.466, Y2=.530, HIDEREF

LINE, L122, X=.466, Y=.510, X=.476, Y=.510

# Output Signal and Splitter

LINE, L123, X=.476, Y=.510, X=.496, Y=.510
LINE, L124, X=.496, Y=.510, X=.660, Y=.510
LINE, L125, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT179, TEXT=Output, X=.656, Y=.495

BOX, B42, X1=.491, Y1=.505, X2=.591, Y2=.525, HIDEREF

LINE, L126, X=.505, Y=.513, X=.515, Y=.513
LINE, L127, X=.515, Y=.513, X=.515, Y=.583

# Diode

LINE, L128, X=.515, Y=.583, X=.520, Y=.583
AMP, A17, X1=.520, Y1=.568, X2=.545, Y2=.598, HIDEREF
LINE, L129, X=.545, Y=.568, X=.545, Y=.598
LINE, L130, X=.545, Y=.583, X=.550, Y=.583

# Output Power readout

FIELD, FIELD13, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.568, X2=.625, Y2=.598

TEXT, TXT180, TEXT=Total Power, X=.595, Y=.613
TEXT, TXT181, TEXT=Volts, X=.660, Y=.582

#
# Links to other schematics
#

# Link to sampler/filter 1 & 2

BOX, B43, X1=.705, Y1=.370, X2=.890, Y2=.420, LINK=SCH4, HIDEREF

TEXT, TXT182, TEXT=Sampler/Filter, X=.797, Y=.385
TEXT, TXT183, TEXT=Modules 1 & 2, X=.797, Y=.405

# Link to sampler/filter 3 & 4

BOX, B44, X1=.705, Y1=.447, X2=.890, Y2=.497, LINK=SCH5, HIDEREF

TEXT, TXT184, TEXT=Sampler/Filter, X=.797, Y=.462
TEXT, TXT185, TEXT=Modules 3 & 4, X=.797, Y=.482

# Link to sampler/filter 7 & 8

BOX, B45, X1=.705, Y1=.524, X2=.890, Y2=.574, LINK=SCH7, HIDEREF
TEXT, TXT186, TEXT=Sampler/Filter, X=.797, Y=.539
TEXT, TXT187, TEXT=Modules 7 & 8, X=.797, Y=.559

# Link to main menu

BOX, B46, X1=.705, Y1=.600, X2=.890, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT188, TEXT=Return to, X=.797, Y=.615
TEXT, TXT189, TEXT=Main Menu, X=.797, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT190, TEXT=Polling Control, X=.798, Y=.100

# Polling control

BUTTON, BTTN32, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.728, y1=.125, x2=.868, y2=.175

BUTTON, BTTN33, TEXT=Update, OUTLINED,
        x1=.728, y1=.200, x2=.868, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.728, Y1=.275, X2=.868, Y2=.325


################################################################################
#
# Schematic 7 - 1.6 GHz Sampler/Filter 7 and 8
#
# This schematic shows samplers 7 and 8.  The user can choose one of four
# inputs and can choose one of four filters.  The user can also read the total
# analog power generated.  The user can enable/disable polling, and can request
# an update on the total power as well as control register readback.  The user
# can also select from four options to go to from this menu.  They will be
# Return to Main Menu, Samplers 1 & 2, Samplers 3 & 4, and Samplers 5 & 6.
#
################################################################################

SCHEMATIC, SCH7, TITLE=Analog Filter Rack Sampler/Filter Modules 7 & 8,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT191, TEXT=ANALOG FILTER RACK SAMPLER/FILTER MODULES 7 AND 8,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B47, X1=.075, Y1=.060, X2=.900, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L131, X=.695, Y=.060, X=.695, Y=.660
LINE, L132, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L133, X=.696, Y=.360, X=.900, Y=.360

#
# Sampler/Filter 7
#

# Title

TEXT, TXT192, TEXT=1.6 GHz Sampler/Filter Module 7, X=.290, Y=.080
TEXT, TXT193, TEXT=4SG7, X=.670, Y=.350

# SP4T Input Selection Switch

SPNTSW, S6, NTHROWS=4, X1=.125, Y2=.185, X2=.145, Y1=.235, ROT=180, HIDEREF

LINE, L134, X=.105, Y=.185, X=.120, Y=.185
LINE, L135, X=.105, Y=.202, X=.120, Y=.202
LINE, L136, X=.105, Y=.218, X=.120, Y=.218
LINE, L137, X=.105, Y=.235, X=.120, Y=.235

TEXT, TXT194, TEXT=Input, X=.118, Y=.150
TEXT, TXT195, TEXT=Select, X=.118, Y=.165

TEXT, TXT196, TEXT=J1, X=.095, Y=.185
TEXT, TXT197, TEXT=J2, X=.095, Y=.202
TEXT, TXT198, TEXT=J3, X=.095, Y=.218
TEXT, TXT199, TEXT=J4, X=.095, Y=.235

# Amplifier

LINE, L138, X=.150, Y=.210, X=.170, Y=.210

AMP, A18, X1=.170, Y1=.190, X2=.210, Y2=.230, HIDEREF

LINE, L139, X=.210, Y=.210, X=.218, Y=.210

# Filter Select

BOX, B48, X1=.218, Y1=.158, X2=.406, Y2=.262, HIDEREF

BUTTON, BTTN34, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.160, X2=.405, Y2=.185
BUTTON, BTTN35, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.185, X2=.405, Y2=.210
BUTTON, BTTN36, TEXT=Spare, X1=.220, Y1=.210, X2=.405, Y2=.235
BUTTON, BTTN37, TEXT=External BPF, X1=.220, Y1=.235, X2=.405, Y2=.260

TEXT, TXT200, TEXT=Filter Select, x=.312, y=.150

# Amplifier

LINE, L140, X=.406, Y=.210, X=.426, Y=.210

AMP, A19, X1=.426, Y1=.190, X2=.466, Y2=.230, HIDEREF

LINE, L141, X=.466, Y=.210, X=.476, Y=.210

# Output Signal and Splitter

LINE, L142, X=.476, Y=.210, X=.496, Y=.210
LINE, L143, X=.496, Y=.210, X=.660, Y=.210
LINE, L144, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT201, TEXT=Output, X=.656, Y=.195

BOX, B49, X1=.491, Y1=.205, X2=.591, Y2=.225, HIDEREF

LINE, L145, X=.505, Y=.213, X=.515, Y=.213
LINE, L146, X=.515, Y=.213, X=.515, Y=.283

# Diode

LINE, L147, X=.515, Y=.283, X=.520, Y=.283
AMP, A20, X1=.520, Y1=.268, X2=.545, Y2=.298, HIDEREF
LINE, L148, X=.545, Y=.268, X=.545, Y=.298
LINE, L149, X=.545, Y=.283, X=.550, Y=.283

# Output Power readout

FIELD, FIELD14, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.268, X2=.625, Y2=.298

TEXT, TXT202, TEXT=Total Power, X=.595, Y=.313
TEXT, TXT203, TEXT=Volts, X=.660, Y=.282

#
# Sampler/Filter 8
#

# Title

TEXT, TXT204, TEXT=1.6 GHz Sampler/Filter Module 8, X=.290, Y=.380
TEXT, TXT205, TEXT=4SG8, X=.670, Y=.650

# SP4T Input Selection Switch

SPNTSW, S7, NTHROWS=4, X1=.125, Y2=.485, X2=.145, Y1=.535, ROT=180, HIDEREF

LINE, L150, X=.105, Y=.485, X=.120, Y=.485
LINE, L151, X=.105, Y=.502, X=.120, Y=.502
LINE, L152, X=.105, Y=.518, X=.120, Y=.518
LINE, L153, X=.105, Y=.535, X=.120, Y=.535

TEXT, TXT206, TEXT=Input, X=.118, Y=.450
TEXT, TXT207, TEXT=Select, X=.118, Y=.465

TEXT, TXT208, TEXT=J1, X=.095, Y=.485
TEXT, TXT209, TEXT=J2, X=.095, Y=.502
TEXT, TXT210, TEXT=J3, X=.095, Y=.518
TEXT, TXT211, TEXT=J4, X=.095, Y=.535

# Amplifier

LINE, L154, X=.150, Y=.510, X=.170, Y=.510

AMP, A21, X1=.170, Y1=.490, X2=.210, Y2=.530, HIDEREF

LINE, L155, X=.210, Y=.510, X=.218, Y=.510

# Filter Select

BOX, B50, X1=.218, Y1=.458, X2=.406, Y2=.562, HIDEREF

BUTTON, BTTN38, TEXT=BPF .8-1.6 GHz, X1=.220, Y1=.460, X2=.405, Y2=.485
BUTTON, BTTN39, TEXT=BPF .8-1.0 GHz, X1=.220, Y1=.485, X2=.405, Y2=.510
BUTTON, BTTN40, TEXT=Spare, X1=.220, Y1=.510, X2=.405, Y2=.535
BUTTON, BTTN41, TEXT=External BPF, X1=.220, Y1=.535, X2=.405, Y2=.560

TEXT, TXT212, TEXT=Filter Select, x=.312, y=.450

# Amplifier

LINE, L156, X=.406, Y=.510, X=.426, Y=.510

AMP, A22, X1=.426, Y1=.490, X2=.466, Y2=.530, HIDEREF

LINE, L157, X=.466, Y=.510, X=.476, Y=.510

# Output Signal and Splitter

LINE, L158, X=.476, Y=.510, X=.496, Y=.510
LINE, L159, X=.496, Y=.510, X=.660, Y=.510
LINE, L160, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT213, TEXT=Output, X=.656, Y=.495

BOX, B51, X1=.491, Y1=.505, X2=.591, Y2=.525, HIDEREF

LINE, L161, X=.505, Y=.513, X=.515, Y=.513
LINE, L162, X=.515, Y=.513, X=.515, Y=.583

# Diode

LINE, L163, X=.515, Y=.583, X=.520, Y=.583
AMP, A23, X1=.520, Y1=.568, X2=.545, Y2=.598, HIDEREF
LINE, L164, X=.545, Y=.568, X=.545, Y=.598
LINE, L165, X=.545, Y=.583, X=.550, Y=.583

# Output Power readout

FIELD, FIELD15, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.553, Y1=.568, X2=.625, Y2=.598

TEXT, TXT214, TEXT=Total Power, X=.595, Y=.613
TEXT, TXT215, TEXT=Volts, X=.660, Y=.582

#
# Links to other schematics
#

# Link to sampler/filter 1 & 2

BOX, B52, X1=.705, Y1=.370, X2=.890, Y2=.420, LINK=SCH4, HIDEREF

TEXT, TXT216, TEXT=Sampler/Filter, X=.797, Y=.385
TEXT, TXT217, TEXT=Modules 1 & 2, X=.797, Y=.405

# Link to sampler/filter 3 & 4

BOX, B53, X1=.705, Y1=.447, X2=.890, Y2=.497, LINK=SCH5, HIDEREF

TEXT, TXT218, TEXT=Sampler/Filter, X=.797, Y=.462
TEXT, TXT219, TEXT=Modules 3 & 4, X=.797, Y=.482

# Link to sampler/filter 5 & 6

BOX, B54, X1=.705, Y1=.524, X2=.890, Y2=.574, LINK=SCH6, HIDEREF
TEXT, TXT220, TEXT=Sampler/Filter, X=.797, Y=.539
TEXT, TXT221, TEXT=Modules 5 & 6, X=.797, Y=.559

# Link to main menu

BOX, B55, X1=.705, Y1=.600, X2=.890, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT222, TEXT=Return to, X=.797, Y=.615
TEXT, TXT223, TEXT=Main Menu, X=.797, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT224, TEXT=Polling Control, X=.798, Y=.100

# Polling control

BUTTON, BTTN42, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.728, y1=.125, x2=.868, y2=.175

BUTTON, BTTN43, TEXT=Update, OUTLINED,
        x1=.728, y1=.200, x2=.868, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.728, Y1=.275, X2=.868, Y2=.325

################################################################################
#
# Schematic 9 - 100 MHz Converter/Filter 1 and 2
#
# This schematic shows converters 1 and 2.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 3 & 4, Filters 5 & 6, Filters 7 & 8, Filters 9 & 10, Filters 11 & 12,
# Filters 13 & 14, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH9, TITLE=Analog Filter Rack Converter/Filter Modules 1 & 2,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT225, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 1 AND 2,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B56, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L166, X=.695, Y=.060, X=.695, Y=.660
LINE, L167, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L168, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 1
#

# Title

TEXT, TXT226, TEXT=100 MHz Converter/Filter Module 1, X=.290, Y=.080
TEXT, TXT227, TEXT=4CF1, X=.670, Y=.350

# inputs

TEXT, TXT228, TEXT=LO input, X=.140, Y=.135

LINE, L169, X=.190, Y=.135, X=.233, Y=.135
LINE, L170, X=.233, Y=.135, X=.233, Y=.184
LINE, L171, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT229, TEXT=RF input, X=.140, Y=.252

LINE, L172, X=.140, Y=.260, X=.140, Y=.290
LINE, L173, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B57, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT230, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L174, X=.233, Y=.280, X=.233, Y=.300

AMP, A24, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L175, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M0, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L176, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B58, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN44, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN45, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN46, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN47, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT231, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L177, X=.466, Y=.210, X=.486, Y=.210

AMP, A25, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L178, X=.526, Y=.210, X=.660, Y=.210
LINE, L179, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT232, TEXT=Output, X=.656, Y=.195

BOX, B59, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L180, X=.545, Y=.213, X=.555, Y=.213
LINE, L181, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L182, X=.555, Y=.283, X=.560, Y=.283
AMP, A26, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L183, X=.585, Y=.268, X=.585, Y=.298
LINE, L184, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD16, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT233, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT234, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 2
#

# Title

TEXT, TXT235, TEXT=100 MHz Converter/Filter Module 2, X=.290, Y=.380
TEXT, TXT236, TEXT=4CF2, X=.670, Y=.650

# inputs

TEXT, TXT237, TEXT=LO input, X=.140, Y=.435

LINE, L185, X=.190, Y=.435, X=.233, Y=.435
LINE, L186, X=.233, Y=.435, X=.233, Y=.484
LINE, L187, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT238, TEXT=RF input, X=.140, Y=.552

LINE, L188, X=.140, Y=.560, X=.140, Y=.590
LINE, L189, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B60, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT239, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L190, X=.233, Y=.580, X=.233, Y=.600

AMP, A27, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L191, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M1, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L192, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B61, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN48, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN49, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN50, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN51, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT240, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L193, X=.466, Y=.510, X=.486, Y=.510

AMP, A28, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L194, X=.526, Y=.510, X=.660, Y=.510
LINE, L195, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT241, TEXT=Output, X=.656, Y=.495

BOX, B62, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L196, X=.545, Y=.513, X=.555, Y=.513
LINE, L197, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L198, X=.555, Y=.583, X=.560, Y=.583
AMP, A29, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L199, X=.585, Y=.568, X=.585, Y=.598
LINE, L200, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD17, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT242, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT243, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 3-4

BOX, B63, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH10, HIDEREF
TEXT, TXT244, TEXT=Converters 3-4, X=.807, Y=.380

# Link to converter/filter 5-6

BOX, B64, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH11, HIDEREF
TEXT, TXT245, TEXT=Converters 5-6, X=.807, Y=.410

# Link to converter/filter 7-8

BOX, B65, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH12, HIDEREF
TEXT, TXT246, TEXT=Converters 7-8, X=.807, Y=.440

# Link to converter/filter 9-10

BOX, B66, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH13, HIDEREF
TEXT, TXT247, TEXT=Converters 9-10, X=.807, Y=.470

# Link to converter/filter 11-12

BOX, B67, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH14, HIDEREF
TEXT, TXT248, TEXT=Converters 11-12, X=.807, Y=.500

# Link to converter/filter 13-14

BOX, B68, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH15, HIDEREF
TEXT, TXT249, TEXT=Converters 13-14, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B69, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT250, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B70, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT251, TEXT=Return to, X=.807, Y=.615
TEXT, TXT252, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT253, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN52, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN53, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 10 - 100 MHz Converter/Filter 3 and 4
#
# This schematic shows converters 3 and 4.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 5 & 6, Filters 7 & 8, Filters 9 & 10, Filters 11 & 12,
# Filters 13 & 14, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH10, TITLE=Analog Filter Rack Converter/Filter Modules 3 & 4,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT254, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 3 AND 4,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B71, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L201, X=.695, Y=.060, X=.695, Y=.660
LINE, L202, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L203, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 3
#

# Title

TEXT, TXT255, TEXT=100 MHz Converter/Filter Module 3, X=.290, Y=.080
TEXT, TXT256, TEXT=4CF3, X=.670, Y=.350

# inputs

TEXT, TXT257, TEXT=LO input, X=.140, Y=.135

LINE, L204, X=.190, Y=.135, X=.233, Y=.135
LINE, L205, X=.233, Y=.135, X=.233, Y=.184
LINE, L206, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT258, TEXT=RF input, X=.140, Y=.252

LINE, L207, X=.140, Y=.260, X=.140, Y=.290
LINE, L208, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B72, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT259, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L209, X=.233, Y=.280, X=.233, Y=.300

AMP, A30, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L210, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M2, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L211, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B73, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN54, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN55, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN56, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN57, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT260, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L212, X=.466, Y=.210, X=.486, Y=.210

AMP, A31, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L213, X=.526, Y=.210, X=.660, Y=.210
LINE, L214, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT261, TEXT=Output, X=.656, Y=.195

BOX, B74, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L215, X=.545, Y=.213, X=.555, Y=.213
LINE, L216, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L217, X=.555, Y=.283, X=.560, Y=.283
AMP, A32, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L218, X=.585, Y=.268, X=.585, Y=.298
LINE, L219, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD18, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT262, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT263, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 4
#

# Title

TEXT, TXT264, TEXT=100 MHz Converter/Filter Module 4, X=.290, Y=.380
TEXT, TXT265, TEXT=4CF4, X=.670, Y=.650

# inputs

TEXT, TXT266, TEXT=LO input, X=.140, Y=.435

LINE, L220, X=.190, Y=.435, X=.233, Y=.435
LINE, L221, X=.233, Y=.435, X=.233, Y=.484
LINE, L222, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT267, TEXT=RF input, X=.140, Y=.552

LINE, L223, X=.140, Y=.560, X=.140, Y=.590
LINE, L224, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B75, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT268, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L225, X=.233, Y=.580, X=.233, Y=.600

AMP, A33, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L226, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M3, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L227, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B76, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN58, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN59, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN60, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN61, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT269, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L228, X=.466, Y=.510, X=.486, Y=.510

AMP, A34, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L229, X=.526, Y=.510, X=.660, Y=.510
LINE, L230, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT270, TEXT=Output, X=.656, Y=.495

BOX, B77, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L231, X=.545, Y=.513, X=.555, Y=.513
LINE, L232, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L233, X=.555, Y=.583, X=.560, Y=.583
AMP, A35, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L234, X=.585, Y=.568, X=.585, Y=.598
LINE, L235, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD19, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT271, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT272, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B78, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT273, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 5-6

BOX, B79, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH11, HIDEREF
TEXT, TXT274, TEXT=Converters 5-6, X=.807, Y=.410

# Link to converter/filter 7-8

BOX, B80, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH12, HIDEREF
TEXT, TXT275, TEXT=Converters 7-8, X=.807, Y=.440

# Link to converter/filter 9-10

BOX, B81, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH13, HIDEREF
TEXT, TXT276, TEXT=Converters 9-10, X=.807, Y=.470

# Link to converter/filter 11-12

BOX, B82, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH14, HIDEREF
TEXT, TXT277, TEXT=Converters 11-12, X=.807, Y=.500

# Link to converter/filter 13-14

BOX, B83, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH15, HIDEREF
TEXT, TXT278, TEXT=Converters 13-14, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B84, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT279, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B85, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT280, TEXT=Return to, X=.807, Y=.615
TEXT, TXT281, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT282, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN62, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN63, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 11 - 100 MHz Converter/Filter 5 and 6
#
# This schematic shows converters 5 and 6.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 3 & 4, Filters 7 & 8, Filters 9 & 10, Filters 11 & 12,
# Filters 13 & 14, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH11, TITLE=Analog Filter Rack Converter/Filter Modules 5 & 6,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT283, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 5 AND 6,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B86, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L236, X=.695, Y=.060, X=.695, Y=.660
LINE, L237, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L238, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 5
#

# Title

TEXT, TXT284, TEXT=100 MHz Converter/Filter Module 5, X=.290, Y=.080
TEXT, TXT285, TEXT=4CF5, X=.670, Y=.350

# inputs

TEXT, TXT286, TEXT=LO input, X=.140, Y=.135

LINE, L239, X=.190, Y=.135, X=.233, Y=.135
LINE, L240, X=.233, Y=.135, X=.233, Y=.184
LINE, L241, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT287, TEXT=RF input, X=.140, Y=.252

LINE, L242, X=.140, Y=.260, X=.140, Y=.290
LINE, L243, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B87, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT288, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L244, X=.233, Y=.280, X=.233, Y=.300

AMP, A36, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L245, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M4, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L246, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B88, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN64, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN65, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN66, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN67, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT289, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L247, X=.466, Y=.210, X=.486, Y=.210

AMP, A37, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L248, X=.526, Y=.210, X=.660, Y=.210
LINE, L249, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT290, TEXT=Output, X=.656, Y=.195

BOX, B89, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L250, X=.545, Y=.213, X=.555, Y=.213
LINE, L251, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L252, X=.555, Y=.283, X=.560, Y=.283
AMP, A38, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L253, X=.585, Y=.268, X=.585, Y=.298
LINE, L254, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD20, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT291, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT292, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 6
#

# Title

TEXT, TXT293, TEXT=100 MHz Converter/Filter Module 6, X=.290, Y=.380
TEXT, TXT294, TEXT=4CF6, X=.670, Y=.650

# inputs

TEXT, TXT295, TEXT=LO input, X=.140, Y=.435

LINE, L255, X=.190, Y=.435, X=.233, Y=.435
LINE, L256, X=.233, Y=.435, X=.233, Y=.484
LINE, L257, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT296, TEXT=RF input, X=.140, Y=.552

LINE, L258, X=.140, Y=.560, X=.140, Y=.590
LINE, L259, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B90, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT297, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L260, X=.233, Y=.580, X=.233, Y=.600

AMP, A39, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L261, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M5, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L262, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B91, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN68, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN69, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN70, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN71, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT298, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L263, X=.466, Y=.510, X=.486, Y=.510

AMP, A40, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L264, X=.526, Y=.510, X=.660, Y=.510
LINE, L265, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT299, TEXT=Output, X=.656, Y=.495

BOX, B92, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L266, X=.545, Y=.513, X=.555, Y=.513
LINE, L267, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L268, X=.555, Y=.583, X=.560, Y=.583
AMP, A41, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L269, X=.585, Y=.568, X=.585, Y=.598
LINE, L270, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD21, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT300, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT301, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B93, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT302, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 3-4

BOX, B94, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH10, HIDEREF
TEXT, TXT303, TEXT=Converters 3-4, X=.807, Y=.410

# Link to converter/filter 7-8

BOX, B95, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH12, HIDEREF
TEXT, TXT304, TEXT=Converters 7-8, X=.807, Y=.440

# Link to converter/filter 9-10

BOX, B96, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH13, HIDEREF
TEXT, TXT305, TEXT=Converters 9-10, X=.807, Y=.470

# Link to converter/filter 11-12

BOX, B97, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH14, HIDEREF
TEXT, TXT306, TEXT=Converters 11-12, X=.807, Y=.500

# Link to converter/filter 13-14

BOX, B98, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH15, HIDEREF
TEXT, TXT307, TEXT=Converters 13-14, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B99, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT308, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B100, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT309, TEXT=Return to, X=.807, Y=.615
TEXT, TXT310, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT311, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN72, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN73, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 12 - 100 MHz Converter/Filter 7 and 8
#
# This schematic shows converters 7 and 8.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 3 & 4, Filters 5 & 6, Filters 9 & 10, Filters 11 & 12,
# Filters 13 & 14, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH12, TITLE=Analog Filter Rack Converter/Filter Modules 7 & 8,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT312, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 7 AND 8,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B101, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L271, X=.695, Y=.060, X=.695, Y=.660
LINE, L272, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L273, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 7
#

# Title

TEXT, TXT313, TEXT=100 MHz Converter/Filter Module 7, X=.290, Y=.080
TEXT, TXT314, TEXT=4CF7, X=.670, Y=.350

# inputs

TEXT, TXT315, TEXT=LO input, X=.140, Y=.135

LINE, L274, X=.190, Y=.135, X=.233, Y=.135
LINE, L275, X=.233, Y=.135, X=.233, Y=.184
LINE, L276, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT316, TEXT=RF input, X=.140, Y=.252

LINE, L277, X=.140, Y=.260, X=.140, Y=.290
LINE, L278, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B102, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT317, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L279, X=.233, Y=.280, X=.233, Y=.300

AMP, A42, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L280, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M6, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L281, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B103, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN74, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN75, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN76, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN77, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT318, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L282, X=.466, Y=.210, X=.486, Y=.210

AMP, A43, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L283, X=.526, Y=.210, X=.660, Y=.210
LINE, L284, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT319, TEXT=Output, X=.656, Y=.195

BOX, B104, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L285, X=.545, Y=.213, X=.555, Y=.213
LINE, L286, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L287, X=.555, Y=.283, X=.560, Y=.283
AMP, A44, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L288, X=.585, Y=.268, X=.585, Y=.298
LINE, L289, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD22, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT320, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT321, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 8
#

# Title

TEXT, TXT322, TEXT=100 MHz Converter/Filter Module 8, X=.290, Y=.380
TEXT, TXT323, TEXT=4CF8, X=.670, Y=.650

# inputs

TEXT, TXT324, TEXT=LO input, X=.140, Y=.435

LINE, L290, X=.190, Y=.435, X=.233, Y=.435
LINE, L291, X=.233, Y=.435, X=.233, Y=.484
LINE, L292, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT325, TEXT=RF input, X=.140, Y=.552

LINE, L293, X=.140, Y=.560, X=.140, Y=.590
LINE, L294, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B105, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT326, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L295, X=.233, Y=.580, X=.233, Y=.600

AMP, A45, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L296, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M7, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L297, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B106, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN78, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN79, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN80, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN81, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT327, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L298, X=.466, Y=.510, X=.486, Y=.510

AMP, A46, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L299, X=.526, Y=.510, X=.660, Y=.510
LINE, L300, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT328, TEXT=Output, X=.656, Y=.495

BOX, B107, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L301, X=.545, Y=.513, X=.555, Y=.513
LINE, L302, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L303, X=.555, Y=.583, X=.560, Y=.583
AMP, A47, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L304, X=.585, Y=.568, X=.585, Y=.598
LINE, L305, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD23, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT329, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT330, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B108, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT331, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 3-4

BOX, B109, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH10, HIDEREF
TEXT, TXT332, TEXT=Converters 3-4, X=.807, Y=.410

# Link to converter/filter 5-6

BOX, B110, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH11, HIDEREF
TEXT, TXT333, TEXT=Converters 5-6, X=.807, Y=.440

# Link to converter/filter 9-10

BOX, B111, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH13, HIDEREF
TEXT, TXT334, TEXT=Converters 9-10, X=.807, Y=.470

# Link to converter/filter 11-12

BOX, B112, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH14, HIDEREF
TEXT, TXT335, TEXT=Converters 11-12, X=.807, Y=.500

# Link to converter/filter 13-14

BOX, B113, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH15, HIDEREF
TEXT, TXT336, TEXT=Converters 13-14, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B114, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT337, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B115, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT338, TEXT=Return to, X=.807, Y=.615
TEXT, TXT339, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT340, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN82, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN83, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 13 - 100 MHz Converter/Filter 9 and 10
#
# This schematic shows converters 9 and 10.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 3 & 4, Filters 5 & 6, Filters 7 & 8, Filters 11 & 12,
# Filters 13 & 14, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH13, TITLE=Analog Filter Rack Converter/Filter Modules 9 & 10,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT341, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 9 AND 10,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B116, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L306, X=.695, Y=.060, X=.695, Y=.660
LINE, L307, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L308, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 9
#

# Title

TEXT, TXT342, TEXT=100 MHz Converter/Filter Module 9, X=.290, Y=.080
TEXT, TXT343, TEXT=4CF9, X=.670, Y=.350

# inputs

TEXT, TXT344, TEXT=LO input, X=.140, Y=.135

LINE, L309, X=.190, Y=.135, X=.233, Y=.135
LINE, L310, X=.233, Y=.135, X=.233, Y=.184
LINE, L311, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT345, TEXT=RF input, X=.140, Y=.252

LINE, L312, X=.140, Y=.260, X=.140, Y=.290
LINE, L313, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B117, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT346, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L314, X=.233, Y=.280, X=.233, Y=.300

AMP, A48, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L315, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M8, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L316, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B118, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN84, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN85, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN86, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN87, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT347, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L317, X=.466, Y=.210, X=.486, Y=.210

AMP, A49, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L318, X=.526, Y=.210, X=.660, Y=.210
LINE, L319, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT348, TEXT=Output, X=.656, Y=.195

BOX, B119, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L320, X=.545, Y=.213, X=.555, Y=.213
LINE, L321, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L322, X=.555, Y=.283, X=.560, Y=.283
AMP, A50, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L323, X=.585, Y=.268, X=.585, Y=.298
LINE, L324, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD24, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT349, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT350, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 10
#

# Title

TEXT, TXT351, TEXT=100 MHz Converter/Filter Module 10, X=.290, Y=.380
TEXT, TXT352, TEXT=4CF10, X=.660, Y=.650

# inputs

TEXT, TXT353, TEXT=LO input, X=.140, Y=.435

LINE, L325, X=.190, Y=.435, X=.233, Y=.435
LINE, L326, X=.233, Y=.435, X=.233, Y=.484
LINE, L327, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT354, TEXT=RF input, X=.140, Y=.552

LINE, L328, X=.140, Y=.560, X=.140, Y=.590
LINE, L329, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B120, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT355, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L330, X=.233, Y=.580, X=.233, Y=.600

AMP, A51, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L331, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M9, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L332, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B121, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN88, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN89, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN90, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN91, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT356, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L333, X=.466, Y=.510, X=.486, Y=.510

AMP, A52, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L334, X=.526, Y=.510, X=.660, Y=.510
LINE, L335, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT357, TEXT=Output, X=.656, Y=.495

BOX, B122, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L336, X=.545, Y=.513, X=.555, Y=.513
LINE, L337, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L338, X=.555, Y=.583, X=.560, Y=.583
AMP, A53, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L339, X=.585, Y=.568, X=.585, Y=.598
LINE, L340, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD25, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT358, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT359, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B123, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT360, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 3-4

BOX, B124, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH10, HIDEREF
TEXT, TXT361, TEXT=Converters 3-4, X=.807, Y=.410

# Link to converter/filter 5-6

BOX, B125, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH11, HIDEREF
TEXT, TXT362, TEXT=Converters 5-6, X=.807, Y=.440

# Link to converter/filter 7-8

BOX, B126, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH12, HIDEREF
TEXT, TXT363, TEXT=Converters 7-8, X=.807, Y=.470

# Link to converter/filter 11-12

BOX, B127, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH14, HIDEREF
TEXT, TXT364, TEXT=Converters 11-12, X=.807, Y=.500

# Link to converter/filter 13-14

BOX, B128, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH15, HIDEREF
TEXT, TXT365, TEXT=Converters 13-14, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B129, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT366, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B130, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT367, TEXT=Return to, X=.807, Y=.615
TEXT, TXT368, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT369, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN92, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN93, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 14 - 100 MHz Converter/Filter 11 and 12
#
# This schematic shows converters 11 and 12.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 3 & 4, Filters 5 & 6, Filters 7 & 8, Filters 9 & 10,
# Filters 13 & 14, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH14, TITLE=Analog Filter Rack Converter/Filter Modules 11 & 12,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT370, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 11 AND 12,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B131, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L341, X=.695, Y=.060, X=.695, Y=.660
LINE, L342, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L343, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 11
#

# Title

TEXT, TXT371, TEXT=100 MHz Converter/Filter Module 11, X=.290, Y=.080
TEXT, TXT372, TEXT=4CF11, X=.660, Y=.350

# inputs

TEXT, TXT373, TEXT=LO input, X=.140, Y=.135

LINE, L344, X=.190, Y=.135, X=.233, Y=.135
LINE, L345, X=.233, Y=.135, X=.233, Y=.184
LINE, L346, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT374, TEXT=RF input, X=.140, Y=.252

LINE, L347, X=.140, Y=.260, X=.140, Y=.290
LINE, L348, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B132, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT375, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L349, X=.233, Y=.280, X=.233, Y=.300

AMP, A54, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L350, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M10, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L351, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B133, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN94, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN95, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN96, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN97, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT376, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L352, X=.466, Y=.210, X=.486, Y=.210

AMP, A55, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L353, X=.526, Y=.210, X=.660, Y=.210
LINE, L354, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT377, TEXT=Output, X=.656, Y=.195

BOX, B134, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L355, X=.545, Y=.213, X=.555, Y=.213
LINE, L356, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L357, X=.555, Y=.283, X=.560, Y=.283
AMP, A56, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L358, X=.585, Y=.268, X=.585, Y=.298
LINE, L359, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD26, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT378, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT379, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 12
#

# Title

TEXT, TXT380, TEXT=100 MHz Converter/Filter Module 12, X=.290, Y=.380
TEXT, TXT381, TEXT=4CF12, X=.660, Y=.650

# inputs

TEXT, TXT382, TEXT=LO input, X=.140, Y=.435

LINE, L360, X=.190, Y=.435, X=.233, Y=.435
LINE, L361, X=.233, Y=.435, X=.233, Y=.484
LINE, L362, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT383, TEXT=RF input, X=.140, Y=.552

LINE, L363, X=.140, Y=.560, X=.140, Y=.590
LINE, L364, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B135, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT384, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L365, X=.233, Y=.580, X=.233, Y=.600

AMP, A57, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L366, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M11, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L367, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B136, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN98, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN99, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN100, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN101, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT385, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L368, X=.466, Y=.510, X=.486, Y=.510

AMP, A58, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L369, X=.526, Y=.510, X=.660, Y=.510
LINE, L370, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT386, TEXT=Output, X=.656, Y=.495

BOX, B137, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L371, X=.545, Y=.513, X=.555, Y=.513
LINE, L372, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L373, X=.555, Y=.583, X=.560, Y=.583
AMP, A59, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L374, X=.585, Y=.568, X=.585, Y=.598
LINE, L375, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD27, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT387, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT388, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B138, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT389, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 3-4

BOX, B139, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH10, HIDEREF
TEXT, TXT390, TEXT=Converters 3-4, X=.807, Y=.410

# Link to converter/filter 5-6

BOX, B140, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH11, HIDEREF
TEXT, TXT391, TEXT=Converters 5-6, X=.807, Y=.440

# Link to converter/filter 7-8

BOX, B141, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH12, HIDEREF
TEXT, TXT392, TEXT=Converters 7-8, X=.807, Y=.470

# Link to converter/filter 9-10

BOX, B142, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH13, HIDEREF
TEXT, TXT393, TEXT=Converters 9-10, X=.807, Y=.500

# Link to converter/filter 13-14

BOX, B143, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH15, HIDEREF
TEXT, TXT394, TEXT=Converters 13-14, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B144, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT395, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B145, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT396, TEXT=Return to, X=.807, Y=.615
TEXT, TXT397, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT398, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN102, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN103, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 15 - 100 MHz Converter/Filter 13 and 14
#
# This schematic shows converters 13 and 14.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 3 & 4, Filters 5 & 6, Filters 7 & 8, Filters 9 & 10,
# Filters 11 & 12, and Filters 15 & 16.
#
################################################################################

SCHEMATIC, SCH15, TITLE=Analog Filter Rack Converter/Filter Modules 13 & 14,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT399, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 13 AND 14,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B146, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L376, X=.695, Y=.060, X=.695, Y=.660
LINE, L377, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L378, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 13
#

# Title

TEXT, TXT400, TEXT=100 MHz Converter/Filter Module 13, X=.290, Y=.080
TEXT, TXT401, TEXT=4CF13, X=.660, Y=.350

# inputs

TEXT, TXT402, TEXT=LO input, X=.140, Y=.135

LINE, L379, X=.190, Y=.135, X=.233, Y=.135
LINE, L380, X=.233, Y=.135, X=.233, Y=.184
LINE, L381, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT403, TEXT=RF input, X=.140, Y=.252

LINE, L382, X=.140, Y=.260, X=.140, Y=.290
LINE, L383, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B147, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT404, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L384, X=.233, Y=.280, X=.233, Y=.300

AMP, A60, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L385, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M12, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L386, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B148, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN104, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN105, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN106, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN107, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT405, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L387, X=.466, Y=.210, X=.486, Y=.210

AMP, A61, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L388, X=.526, Y=.210, X=.660, Y=.210
LINE, L389, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT406, TEXT=Output, X=.656, Y=.195

BOX, B149, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L390, X=.545, Y=.213, X=.555, Y=.213
LINE, L391, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L392, X=.555, Y=.283, X=.560, Y=.283
AMP, A62, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L393, X=.585, Y=.268, X=.585, Y=.298
LINE, L394, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD28, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT407, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT408, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 14
#

# Title

TEXT, TXT409, TEXT=100 MHz Converter/Filter Module 14, X=.290, Y=.380
TEXT, TXT410, TEXT=4CF14, X=.660, Y=.650

# inputs

TEXT, TXT411, TEXT=LO input, X=.140, Y=.435

LINE, L395, X=.190, Y=.435, X=.233, Y=.435
LINE, L396, X=.233, Y=.435, X=.233, Y=.484
LINE, L397, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT412, TEXT=RF input, X=.140, Y=.552

LINE, L398, X=.140, Y=.560, X=.140, Y=.590
LINE, L399, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B150, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT413, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L400, X=.233, Y=.580, X=.233, Y=.600

AMP, A63, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L401, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M13, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L402, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B151, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN108, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN109, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN110, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN111, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT414, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L403, X=.466, Y=.510, X=.486, Y=.510

AMP, A64, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L404, X=.526, Y=.510, X=.660, Y=.510
LINE, L405, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT415, TEXT=Output, X=.656, Y=.495

BOX, B152, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L406, X=.545, Y=.513, X=.555, Y=.513
LINE, L407, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L408, X=.555, Y=.583, X=.560, Y=.583
AMP, A65, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L409, X=.585, Y=.568, X=.585, Y=.598
LINE, L410, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD29, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT416, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT417, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B153, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT418, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 3-4

BOX, B154, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH10, HIDEREF
TEXT, TXT419, TEXT=Converters 3-4, X=.807, Y=.410

# Link to converter/filter 5-6

BOX, B155, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH11, HIDEREF
TEXT, TXT420, TEXT=Converters 5-6, X=.807, Y=.440

# Link to converter/filter 7-8

BOX, B156, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH12, HIDEREF
TEXT, TXT421, TEXT=Converters 7-8, X=.807, Y=.470

# Link to converter/filter 9-10

BOX, B157, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH13, HIDEREF
TEXT, TXT422, TEXT=Converters 9-10, X=.807, Y=.500

# Link to converter/filter 11-12

BOX, B158, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH14, HIDEREF
TEXT, TXT423, TEXT=Converters 11-12, X=.807, Y=.530

# Link to converter/filter 15-16

BOX, B159, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH16, HIDEREF
TEXT, TXT424, TEXT=Converters 15-16, X=.807, Y=.560

# Link to main menu

BOX, B160, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT425, TEXT=Return to, X=.807, Y=.615
TEXT, TXT426, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT427, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN112, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN113, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325

################################################################################
#
# Schematic 16 - 100 MHz Converter/Filter 15 and 16
#
# This schematic shows converters 15 and 16.  The user can choose one of four
# filters.  The user can also read the total analog power generated.
# The user can enable/disable polling, and can request an update on the 
# total power as well as control register readback.  The user can also select
# from eight options to go to from this menu.  They will be Return to Main Menu,
# Filters 1 & 2, Filters 3 & 4, Filters 5 & 6, Filters 7 & 8, Filters 9 & 10,
# Filters 11 & 12, and Filters 13 & 14.
#
################################################################################

SCHEMATIC, SCH16, TITLE=Analog Filter Rack Converter/Filter Modules 15 & 16,
           WIDTH=.976, HEIGHT=.713

#
# Title
#

TEXT, TXT428, TEXT=ANALOG FILTER RACK CONVERTER/FILTER MODULES 15 AND 16,
         X=.480, Y=.021

#
# Basic Schematic shape
#

# outside box

BOX, B161, X1=.075, Y1=.060, X2=.920, Y2=.660, HIDEREF

# lines to divide the samplers apart

LINE, L411, X=.695, Y=.060, X=.695, Y=.660
LINE, L412, X=.075, Y=.360, X=.695, Y=.360, PATTERN=0x5555
LINE, L413, X=.696, Y=.360, X=.920, Y=.360

#
# Converter/Filter 15
#

# Title

TEXT, TXT429, TEXT=100 MHz Converter/Filter Module 15, X=.290, Y=.080
TEXT, TXT430, TEXT=4CF15, X=.660, Y=.350

# inputs

TEXT, TXT431, TEXT=LO input, X=.140, Y=.135

LINE, L414, X=.190, Y=.135, X=.233, Y=.135
LINE, L415, X=.233, Y=.135, X=.233, Y=.184
LINE, L416, X=.233, Y=.181, X=.233, Y=.183, HARROW

TEXT, TXT432, TEXT=RF input, X=.140, Y=.252

LINE, L417, X=.140, Y=.260, X=.140, Y=.290
LINE, L418, X=.140, Y=.297, X=.140, Y=.299, HARROW

# LPF

BOX, B162, X1=.107, Y1=.300, X2=.250, Y2=.323, HIDEREF

TEXT, TXT433, TEXT=LPF 485 MHz, X=.180, Y=.313


# Amplifier

LINE, L419, X=.233, Y=.280, X=.233, Y=.300

AMP, A66, X1=.213, Y1=.240, X2=.253, Y2=.280, ROT=90, HIDEREF

LINE, L420, X=.233, Y=.240, X=.233, Y=.235

# Mixer

MIXER, M14, x=.233, Y=.210, RADIUS=.025, HIDEREF

LINE, L421, X=.258, Y=.210, X=.268, Y=.210

# Filter Select

BOX, B163, X1=.268, Y1=.158, X2=.466, Y2=.262, HIDEREF

BUTTON, BTTN114, TEXT=BPF 50-100 MHz, X1=.270, Y1=.160, X2=.465, Y2=.185
BUTTON, BTTN115, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.185, X2=.465, Y2=.210
BUTTON, BTTN116, TEXT=Spare, X1=.270, Y1=.210, X2=.465, Y2=.235
BUTTON, BTTN117, TEXT=External BPF, X1=.270, Y1=.235, X2=.465, Y2=.260

TEXT, TXT434, TEXT=Filter Select, X=.367, Y=.150

# Amplifier

LINE, L422, X=.466, Y=.210, X=.486, Y=.210

AMP, A67, X1=.486, Y1=.190, X2=.526, Y2=.230, HIDEREF

# Output Signal and Splitter

LINE, L423, X=.526, Y=.210, X=.660, Y=.210
LINE, L424, X=.660, Y=.210, X=.661, Y=.210, HARROW

TEXT, TXT435, TEXT=Output, X=.656, Y=.195

BOX, B164, X1=.531, Y1=.205, X2=.601, Y2=.225, HIDEREF

LINE, L425, X=.545, Y=.213, X=.555, Y=.213
LINE, L426, X=.555, Y=.213, X=.555, Y=.283

# Diode

LINE, L427, X=.555, Y=.283, X=.560, Y=.283
AMP, A68, X1=.560, Y1=.268, X2=.585, Y2=.298, HIDEREF
LINE, L428, X=.585, Y=.268, X=.585, Y=.298
LINE, L429, X=.585, Y=.283, X=.590, Y=.283

# Output Power readout

FIELD, FIELD30, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.268, X2=.665, Y2=.298

TEXT, TXT436, TEXT=Total Power, X=.620, Y=.313
TEXT, TXT437, TEXT=V, X=.680, Y=.282

#
# Converter/Filter 16
#

# Title

TEXT, TXT438, TEXT=100 MHz Converter/Filter Module 16, X=.290, Y=.380
TEXT, TXT439, TEXT=4CF16, X=.660, Y=.650

# inputs

TEXT, TXT440, TEXT=LO input, X=.140, Y=.435

LINE, L430, X=.190, Y=.435, X=.233, Y=.435
LINE, L431, X=.233, Y=.435, X=.233, Y=.484
LINE, L432, X=.233, Y=.481, X=.233, Y=.483, HARROW

TEXT, TXT441, TEXT=RF input, X=.140, Y=.552

LINE, L433, X=.140, Y=.560, X=.140, Y=.590
LINE, L434, X=.140, Y=.597, X=.140, Y=.599, HARROW

# LPF

BOX, B165, X1=.107, Y1=.600, X2=.250, Y2=.623, HIDEREF

TEXT, TXT442, TEXT=LPF 485 MHz, X=.180, Y=.613


# Amplifier

LINE, L435, X=.233, Y=.580, X=.233, Y=.600

AMP, A69, X1=.213, Y1=.540, X2=.253, Y2=.580, ROT=90, HIDEREF

LINE, L436, X=.233, Y=.540, X=.233, Y=.535

# Mixer

MIXER, M15, x=.233, Y=.510, RADIUS=.025, HIDEREF

LINE, L437, X=.258, Y=.510, X=.268, Y=.510

# Filter Select

BOX, B166, X1=.268, Y1=.458, X2=.466, Y2=.562, HIDEREF

BUTTON, BTTN118, TEXT=BPF 50-100 MHz, X1=.270, Y1=.460, X2=.465, Y2=.485
BUTTON, BTTN119, TEXT=BPF 25-37.5 MHz, X1=.270, Y1=.485, X2=.465, Y2=.510
BUTTON, BTTN120, TEXT=Spare, X1=.270, Y1=.510, X2=.465, Y2=.535
BUTTON, BTTN121, TEXT=External BPF, X1=.270, Y1=.535, X2=.465, Y2=.560

TEXT, TXT443, TEXT=Filter Select, X=.367, Y=.450

# Amplifier

LINE, L438, X=.466, Y=.510, X=.486, Y=.510

AMP, A70, X1=.486, Y1=.490, X2=.526, Y2=.530, HIDEREF

# Output Signal and Splitter

LINE, L439, X=.526, Y=.510, X=.660, Y=.510
LINE, L440, X=.660, Y=.510, X=.661, Y=.510, HARROW

TEXT, TXT444, TEXT=Output, X=.656, Y=.495

BOX, B167, X1=.531, Y1=.505, X2=.601, Y2=.525, HIDEREF

LINE, L441, X=.545, Y=.513, X=.555, Y=.513
LINE, L442, X=.555, Y=.513, X=.555, Y=.583

# Diode

LINE, L443, X=.555, Y=.583, X=.560, Y=.583
AMP, A71, X1=.560, Y1=.568, X2=.585, Y2=.598, HIDEREF
LINE, L444, X=.585, Y=.568, X=.585, Y=.598
LINE, L445, X=.585, Y=.583, X=.590, Y=.583

# Output Power readout

FIELD, FIELD31, FTYPE=REAL, NCHAR=6, OUTLINED, 3D,
       X1=.593, Y1=.568, X2=.665, Y2=.598

TEXT, TXT445, TEXT=Total Power, X=.620, Y=.613
TEXT, TXT446, TEXT=V, X=.680, Y=.582

#
# Links to other schematics
#

# Link to converter/filter 1-2

BOX, B168, X1=.705, Y1=.370, X2=.910, Y2=.390, LINK=SCH9, HIDEREF
TEXT, TXT447, TEXT=Converters 1-2, X=.807, Y=.380

# Link to converter/filter 3-4

BOX, B169, X1=.705, Y1=.400, X2=.910, Y2=.420, LINK=SCH10, HIDEREF
TEXT, TXT448, TEXT=Converters 3-4, X=.807, Y=.410

# Link to converter/filter 5-6

BOX, B170, X1=.705, Y1=.430, X2=.910, Y2=.450, LINK=SCH11, HIDEREF
TEXT, TXT449, TEXT=Converters 5-6, X=.807, Y=.440

# Link to converter/filter 7-8

BOX, B171, X1=.705, Y1=.460, X2=.910, Y2=.480, LINK=SCH12, HIDEREF
TEXT, TXT450, TEXT=Converters 7-8, X=.807, Y=.470

# Link to converter/filter 9-10

BOX, B172, X1=.705, Y1=.490, X2=.910, Y2=.510, LINK=SCH13, HIDEREF
TEXT, TXT451, TEXT=Converters 9-10, X=.807, Y=.500

# Link to converter/filter 11-12

BOX, B173, X1=.705, Y1=.520, X2=.910, Y2=.540, LINK=SCH14, HIDEREF
TEXT, TXT452, TEXT=Converters 11-12, X=.807, Y=.530

# Link to converter/filter 13-14

BOX, B174, X1=.705, Y1=.550, X2=.910, Y2=.570, LINK=SCH15, HIDEREF
TEXT, TXT453, TEXT=Converters 13-14, X=.807, Y=.560

# Link to main menu

BOX, B175, X1=.705, Y1=.600, X2=.910, Y2=.650, HIDEREF, LINK=SCH1
TEXT, TXT454, TEXT=Return to, X=.807, Y=.615
TEXT, TXT455, TEXT=Main Menu, X=.807, Y=.635

#
# Polling Control Buttons
#

# first a title

TEXT, TXT456, TEXT=Polling Control, X=.808, Y=.100

# Polling control

BUTTON, BTTN122, TEXT=Poll Off, TOGGLE, OUTLINED,
        x1=.738, y1=.125, x2=.878, y2=.175

BUTTON, BTTN123, TEXT=Update, OUTLINED,
        x1=.738, y1=.200, x2=.878, y2=.250

BUTTON, BTTN124, TEXT=Init, OUTLINED,
        X1=.738, Y1=.275, X2=.878, Y2=.325
