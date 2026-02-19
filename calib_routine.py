#############################
# ELEC 4423 RF Lab
# Lab 4
# The Freqs: Gabe, Nick, Vicente, Joe
# Fall 2025
############################
#import time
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
print('Setting up frequency window, number of points...')
inst.write(':sens:freq:star 1.0e6')
inst.write(':sens:freq:stop 1.0e9')
inst.write(':sens:swe:poin 1000')

# Set IF bandwidth to 1kHz
print('Setting up IF bandwidth and output power...')
inst.write(':sens:band 1e3')
#Set output to -5dBm for calibration.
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
    #s_mags_2 = np.sqrt(s_mags)
    s_dB = np.multiply(np.log10(s_mags), 20) # Convert mags to dB. (20log(mag))
    all_s_dB.append(s_dB)


########################################################
# Plot traces
########################################################
# Plot four S params
############################
plot_4_params('S-params for thru connection (17-Oct)', s_names, 'Frequency (MHz)', 'Power (dB)', freqs, all_s_dB)
plt.show(block=True)
