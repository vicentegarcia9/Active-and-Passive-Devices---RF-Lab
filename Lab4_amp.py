#############################
# ELEC 4423 RF Lab
# Lab 4
# The Freqs: Gabe, Nick, Vicente, Joe
# Fall 2025
############################
import time
import pyvisa as visa
import matplotlib.pyplot as plt
import numpy as np
from operator import add
from plotter import plot_4_params, plot_5_params

#############################
# Establish connection with the VNA
#############################
# Begin VISA connection process and scan for VISA devices to connect to.
print("Scanning for connected VISA devices.")
rm = visa.ResourceManager()
print('VISA devices found: {}'.format(rm.list_resources()))

# Copy instrument address as found from the scanned devices. Or use the Keysight I/O program to find VISA address.
# Typically this is the first resource. It could be the 2nd if another device previously plugged-in.
addr = rm.list_resources()[1]

# Open the connection. Default buffer size and timeouts are acceptable.
inst = rm.open_resource(addr, open_timeout=3000)
print("Connection open.")
print("Instrument ID: {}".format(inst.query("*IDN?")))


#############################
# Configure traces and parameters
#############################
# Set trigger commands for NA
print('Setting up triggers...')
inst.write(':trig:poin on')
inst.write(':trig:sour int')
inst.write(':init1:cont on')

print('Setting format of data...')
inst.write(':form:data real') # Binary data
inst.write(':form:bord swap') # Swap LSB and MSB if using E5061B
print("Data format is: {}".format(inst.query(":form:data?"))) # Inspect this printout to verify data format on instrument.

print('Defining traces...')
inst.write(':calc1:par:coun 4')
inst.write(':calc1:par1:def s11')
inst.write(':calc1:par2:def s21')
inst.write(':calc1:par3:def s12')
inst.write(':calc1:par4:def s22')

# Set frequency window, number of datapoints.
inst.write(':sens:freq:star 1.0e6')
inst.write(':sens:freq:stop 1.0e9')
inst.write(':sens:swe:poin 1000')
# Set IF bandwidth to 1kHz
inst.write(':sens:band 1e3')
#Set output power (-20 dBm when evaluating our amp)
inst.write(':sour:pow -20')

#############################
# Aquire and convert trace data
#############################
print('Aquiring trace data...')
# sxy contains [real0, imag0, real1, imag1, ...]
inst.write(':calc1:par1:sel')
s11 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd') #'d' interprets bindary data as type double
inst.write(':calc1:par2:sel')
s21 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd')
inst.write(':calc1:par3:sel')
s12 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd')
inst.write(':calc1:par4:sel')
s22 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd')
inst.write(':calc1:par1:sel') # Since we're also looking at the SA screen, re-select trace 1.
all_s = [s11, s21, s12, s22]
s_names = ['S11', 'S21', 'S12', 'S22']

freqs = inst.query_binary_values(':sens1:freq:data?', datatype = 'd')
freqs = np.array(freqs) / 1e6 # Convert Hz to MHz

# Get S magnitudes. And convert power data from VNA to dB
all_s_mags = []
all_s_dB = []
for s in all_s:
    s_mags = [np.sqrt(s[i]**2 + s[i+1]**2) for i in range(0, len(s), 2)] # Calc the mags of the real+imag pairs.
    s_dB = np.multiply(np.log10(s_mags), 20) # Convert mags to dB. (20log(mag))
    all_s_mags.append(s_mags)
    all_s_dB.append(s_dB)

# Get the phases.
all_s_phase = []
for s in all_s:
    #s_phase = [np.angle(s[i] + s[i+1], deg=True) for i in range(0, len(s), 2)]
    s_phase = [np.arctan(s[i+1]/s[i])*180/np.pi for i in range (0, len(s), 2)]
    all_s_phase.append(s_phase)

########################################################
# Gains
########################################################

#############################
# Plot forward and reverse gains (unpowred)
#############################
# Note: all_s = [s11, s21, s12, s22]
figure, axis = plt.subplots(1, 2)
figure.suptitle("Forward and Reverse Gain (unpowered amp)", fontsize = 16)
x_vals = freqs
xlabel = 'Frequency (MHz)'
ylabel = 'Gain (dB)'
# Note S21 is forward
axis[0].plot(x_vals, all_s_dB[1])
axis[0].set_title(s_names[1])
axis[0].set_xlabel(xlabel)
axis[0].set_ylabel(ylabel)

# Note S12 is reverse
axis[1].plot(x_vals, all_s_dB[2])
axis[1].set_title(s_names[2])
axis[1].set_xlabel(xlabel)
axis[1].set_ylabel(ylabel)

plt.show(block=True)


# Plot all gains (powered)
#############################
plot_4_params('S-params for Amp (powered)', s_names, 'Frequency (MHz)', 'Power (dB)', freqs, all_s_dB)
plt.show(block=True)

# Calculate flatness
# Get max and min
# S21 is 'forward'
s21_gain_max = np.max(all_s_dB[1])
s21_gain_min = np.min(all_s_dB[1])
flatness = s21_gain_max - s21_gain_min
print(f"Gain max: {s21_gain_max} and min: {s21_gain_min}")
print(f"S21 flatness is: {flatness}")


########################################################
# Calc and plot K-factor
########################################################
print("Working on k-factor...")
# Calc k-factor
# s_names: [s11, s21, s12, s22]
#s11_mags = np.array(all_s_mags[0])
#s21_mags = np.array(all_s_mags[1])
#s12_mags = np.array(all_s_mags[2])
#s22_mags = np.array(all_s_mags[3])
s11_mags = np.array(all_s[0])
s21_mags = np.array(all_s[1])
s12_mags = np.array(all_s[2])
s22_mags = np.array(all_s[3])

s11_mags2 = np.empty(1)
s21_mags2 = np.empty(1)
s12_mags2 = np.empty(1)
s22_mags2 = np.empty(1)

for i in range(len(s11_mags)):
    if (i+1)%2 == 0:
        s11_mags[i] = s11_mags[i]*1j
        s11_mags2 = s11_mags2.append(s11_mags[i-1]+s11_mags[i])
for i in range(len(s12_mags)):
    if (i+1)%2 == 0:
        s12_mags[i] = s12_mags[i]*1j
        s12_mags2 = s12_mags2.append(s12_mags[i-1]+s12_mags[i])
for i in range(len(s21_mags)):
    if (i+1)%2 == 0:
        s21_mags[i] = s21_mags[i]*1j
        s21_mags2 = s21_mags2.append(s21_mags[i-1]+s21_mags[i])
for i in range(len(s22_mags)):
    if (i+1)%2 == 0:
        s22_mags[i] = s22_mags[i]*1j
        s22_mags2 = s22_mags2.append(s22_mags[i-1]+s22_mags[i])
delta = np.multiply(s11_mags, s22_mags) - np.multiply(s12_mags, s21_mags)
#k_factor = (1 - np.square(s11_mags) - np.square(s22_mags) + np.square(delta)) / (2 * np.multiply(s21_mags, s12_mags))
k_factor = (1 - np.square(s11_mags) - np.square(s22_mags) + np.square(delta)) / (2 * np.multiply(s21_mags, s12_mags))

plt.title("K-Factor")
plt.xlabel("Frequency (MHz)")
plt.ylabel("Stability (K)")
plt.plot(freqs, k_factor)
plt.show(block=True) # block=True suspends the scrip until the plot window is closed


########################################################
# Get and plot Group Delay
########################################################
# Get all group delays
#############################
print("Working on group delays...")
inst.write(':calc1:par1:sel') # Selece S11 trace
inst.write(':calc1:form gdel') # Calculate the group delay.
s11_group_delay = inst.query_binary_values(':calc1:data:fdat?', datatype = 'd')
s11_group_delay = [x for x in s11_group_delay if x % 2 !=0] # Drop the even indicies (all are zero)
s11_group_delay = np.multiply(np.array(s11_group_delay), 1e12) # Convert to picoseconds

inst.write(':calc1:par2:sel') # Selece S21 trace
inst.write(':calc1:form gdel') # Calculate the group delay.
s21_group_delay = inst.query_binary_values(':calc1:data:fdat?', datatype = 'd')
s21_group_delay = [x for x in s21_group_delay if x % 2 !=0] # Drop the even indicies (all are zero)
s21_group_delay = np.multiply(np.array(s21_group_delay), 1e12) # Convert to picoseconds

inst.write(':calc1:par3:sel') # Selece S12 trace
inst.write(':calc1:form gdel') # Calculate the group delay.
s12_group_delay = inst.query_binary_values(':calc1:data:fdat?', datatype = 'd')
s12_group_delay = [x for x in s12_group_delay if x % 2 !=0] # Drop the even indicies (all are zero)
s12_group_delay = np.multiply(np.array(s12_group_delay), 1e12) # Convert to picoseconds

inst.write(':calc1:par4:sel') # Selece S12 trace
inst.write(':calc1:form gdel') # Calculate the group delay.
s22_group_delay = inst.query_binary_values(':calc1:data:fdat?', datatype = 'd')
s22_group_delay = [x for x in s22_group_delay if x % 2 !=0] # Drop the even indicies (all are zero)
s22_group_delay = np.multiply(np.array(s22_group_delay), 1e12) # Convert to picoseconds

# Note s_names = ['S11', 'S21', 'S12', 'S22']
all_delays = [s11_group_delay, s21_group_delay, s12_group_delay, s22_group_delay]

# Plot all group delays (powered)
#############################
plot_4_params('Group delays for Amp (powered)', s_names, 'Frequency (MHz)', 'Delay (pS)', freqs, all_delays)
plt.show(block=True)


########################################################
# Add 10 dB attenuator to output.
# Assuming flat accross all frequencies
########################################################
print('Now vary power on the VNA...')
inst.write(':calc1:par1:sel') # Selece S11 trace
inst.write(':calc1:form mlog') # Calculate the group delay.
inst.write(':calc1:par2:sel') # Selece S11 trace
inst.write(':calc1:form mlog') # Calculate the group delay.
inst.write(':calc1:par3:sel') # Selece S11 trace
inst.write(':calc1:form mlog') # Calculate the group delay.
inst.write(':calc1:par4:sel') # Selece S11 trace
inst.write(':calc1:form mlog') # Calculate the group delay.

powers = [
    '-15',
    '-10',
    '-7',
    '-3', 
    '0'
]

s21_dBs = []

for i in range(0, len(powers)):
    print(f'Setting power to {powers[i]}')
    inst.write(f':sour:pow {powers[i]}')
    # inst.write(':calc1:par1:sel')
    # s11 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd') #'d' interprets bindary data as type double
    inst.write(':calc1:par2:sel')
    s21 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd')
    # inst.write(':calc1:par3:sel')
    # s12 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd')
    # inst.write(':calc1:par4:sel')
    # s22 = inst.query_binary_values(':calc1:data:sdat?', datatype = 'd')
    # all_s = [s11, s21, s12, s22]
    # s_names = ['S11', 'S21', 'S12', 'S22']

    # # Get S magnitudes. And convert power data from VNA to dB
    # # ADD 10 dB
    # all_s_mags = []
    # all_s_dB = []
    # for s in all_s:
    #     s_mags = [np.sqrt(s[i]**2 + s[i+1]**2) for i in range(0, len(s), 2)] # Calc the mags of the real+imag pairs.
    #     s_dB = np.multiply(np.log10(s_mags), 20) # Convert mags to dB. (10log(mag), not 20log(mag)).
    #     s_dB = s_dB + 10 # Add 10 dB to account for the 10 dB attenuator in-line.
    #     all_s_mags.append(s_mags)
    #     all_s_dB.append(s_dB)
    s21_mags = [np.sqrt(s21[j]**2 + s21[j+1]**2) for j in range(0, len(s21), 2)] # Calc the mags of the real+imag pairs.
    s21_mags = np.array(s21_mags)
    s21_dB = np.multiply(np.log10(s21_mags), 20) # Convert mags to dB. (10log(mag), not 20log(mag)).
    s21_dB = s21_dB + 10 # Add 10 dB to account for the 10 dB attenuator in-line.
    s21_dBs.append(s21_dB)
    time.sleep(3)

freqs = inst.query_binary_values(':sens1:freq:data?', datatype = 'd')
freqs = np.array(freqs) / 1e6 # Convert Hz to MHz

    # #############################
    # # Plot
    # #############################
    # plot_4_params(f'Gains for {powers[i]} dBm',
    #                       s_names,
    #                       'Frequency (MHz)',
    #                       'Gain (dBm)',
    #                       freqs,
    #                       all_s_dB,
    #                       0,
    #                       0,
    #                       -80,
    #                       30)
    # plt.show(block=True)
graph_titles = [
    '-15 dBm',
    '-10 dBm',
    '-7 dBm',
    '-3 dBm', 
    '0 dBm',
    'unused plot'
]

plot_5_params(
    'S21 Gains at different sweep powers',
    graph_titles,
    'Frequency (MHz)',
    'Power (dBm)',
    freqs,
    s21_dBs,
    0,
    0,
    0,
    30)
plt.show(block=True)

########################################################
# Mag of forward gain at 750 MHz as a fxn of power
########################################################
# Get the previous S21 mags at 750 MHz
# Get index of 750 MHz

index_of_750 = 0
for i in range(0, len(freqs)):
    if freqs[i] == 750:
        index_of_750 = i

s21_at_750 = []
for i in range(0, len(powers)):
    #get the power at 750
    s21_at_750.append(s21_dBs[i][index_of_750])


plt.plot(powers, s21_at_750)
plt.xlabel('Sweep power (dBm)')
plt.ylabel('Gain (dB)')
plt.title('Amp gain at 750 MHz')

plt.show(block=True)