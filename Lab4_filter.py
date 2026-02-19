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
from plotter import plot_4_params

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
#Set output power.
inst.write(':sour:pow -5')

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

# Convert power data from VNA to dB
all_s_dB = []
for s in all_s:
    s_mags = [np.sqrt(s[i]**2 + s[i+1]**2) for i in range(0, len(s), 2)] # Calc the mags of the real+imag pairs.
    s_dB = np.multiply(np.log10(s_mags), 20) # Convert mags to dB. (20log(mag))
    all_s_dB.append(s_dB)

# Get the phases.
all_s_phase = []
for s in all_s:
    #s_phase = [np.angle(s[i] + s[i+1], deg=True) for i in range(0, len(s), 2)]
    s_phase = [np.arctan(s[i+1]/s[i])*180/np.pi for i in range (0, len(s), 2)]
    all_s_phase.append(s_phase)

########################################################
# Plot traces
########################################################
# Plot four S phases
#############################
figure, axis = plt.subplots(2, 2)
figure.suptitle("Unknown filter - Phases", fontsize = 16)
x_vals = freqs
xlabel = 'Frequency (MHz)'
ylabel = 'Phase (Deg)'
axis[0, 0].plot(x_vals, all_s_phase[0])
axis[0, 0].set_title(s_names[0])
axis[0, 0].set_xlabel(xlabel)
axis[0, 0].set_ylabel(ylabel)

axis[0, 1].plot(x_vals, all_s_phase[1])
axis[0, 1].set_title(s_names[1])
axis[0, 1].set_xlabel(xlabel)
axis[0, 1].set_ylabel(ylabel)

axis[1, 0].plot(x_vals, all_s_phase[2])
axis[1, 0].set_title(s_names[2])
axis[1, 0].set_xlabel(xlabel)
axis[1, 0].set_ylabel(ylabel)

axis[1, 1].plot(x_vals, all_s_phase[3])
axis[1, 1].set_title(s_names[3])
axis[1, 1].set_xlabel(xlabel)
axis[1, 1].set_ylabel(ylabel)

plt.show(block=True)


# For S12, S21, find the first frequency value of -3dB
for i in range(0, len(all_s_dB[1])):
    if all_s_dB[1][i] > -3.0:
        print(freqs[i])
        exit()


# Get the group delay in picoseconds, forward direction.
inst.write(':calc1:par2:sel') # Selece S21 trace
inst.write(':calc1:form gdel') # Calculate the group delay.
s21_group_delay = inst.query_binary_values(':calc1:data:fdat?', datatype = 'd')
s21_group_delay = [x for x in s21_group_delay if x % 2 !=0] # Drop the even indicies (all are zero)
s21_group_delay = np.multiply(np.array(s21_group_delay), 1e12)
# Reference syntax from lab manual:inst.write(':calc1:data:fdat?')

# Get the group delay in picoseconds, forward REFLECTION.
inst.write(':calc1:par1:sel') # Selece S11 trace
inst.write(':calc1:form gdel') # Calculate the group delay.
s11_group_delay = inst.query_binary_values(':calc1:data:fdat?', datatype = 'd')
s11_group_delay = [x for x in s11_group_delay if x % 2 !=0] # Drop the even indicies (all are zero)
s11_group_delay = np.multiply(np.array(s11_group_delay), 1e12)

# Plot group delay
#############################
figure, axis = plt.subplots(1, 2)
figure.suptitle("Group Delay", fontsize = 16)
x_vals = freqs
xlabel = 'Frequency (MHz)'
ylabel = 'Group Delay (pS)'
axis[0].plot(x_vals, s21_group_delay)
axis[0].set_title('S21 Group Delay')
axis[0].set_xlabel(xlabel)
axis[0].set_ylabel(ylabel)

axis[1].plot(x_vals, s11_group_delay)
axis[1].set_title('S11 Group Delay')
axis[1].set_xlabel(xlabel)
axis[1].set_ylabel(ylabel)
plt.show(block=True)
