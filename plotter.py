#############################
# ELEC 4423 RF Lab
# Lab 4
# The Freqs: Gabe, Nick, Vicente, Joe
# Fall 2025
############################
import matplotlib.pyplot as plt
from typing import List

# Generate 4x4 plots, all with same x, y axes
# Individual titles must be provided as a list.
# xvals should be an un-nested list.
# yvals should be a list of lists
def plot_4_params(supertitle: str, 
                  plot_titles: List[str],
                  xlabel: str, 
                  ylabel: str,
                  xvals: List[int], 
                  yvals: List[List[float]],
                  xlow: int = 0,
                  xhigh: int = 0,
                  ylow: int = 0,
                  yhigh: int = 0):

    figure, axis = plt.subplots(2, 2)
    figure.suptitle(supertitle, fontsize = 16)
    axis[0, 0].plot(xvals, yvals[0])
    axis[0, 0].set_title(plot_titles[0])
    axis[0, 0].set_xlabel(xlabel)
    axis[0, 0].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[0, 0].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[0, 0].set_ylim(ylow, yhigh)

    axis[0, 1].plot(xvals, yvals[1])
    axis[0, 1].set_title(plot_titles[1])
    axis[0, 1].set_xlabel(xlabel)
    axis[0, 1].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[0, 1].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[0, 1].set_ylim(ylow, yhigh)

    axis[1, 0].plot(xvals, yvals[2])
    axis[1, 0].set_title(plot_titles[2])
    axis[1, 0].set_xlabel(xlabel)
    axis[1, 0].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[1, 0].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[1, 0].set_ylim(ylow, yhigh)

    axis[1, 1].plot(xvals, yvals[3])
    axis[1, 1].set_title(plot_titles[3])
    axis[1, 1].set_xlabel(xlabel)
    axis[1, 1].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[1, 1].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[1, 1].set_ylim(ylow, yhigh)

def plot_5_params(supertitle: str, 
                  plot_titles: List[str],
                  xlabel: str, 
                  ylabel: str,
                  xvals: List[int], 
                  yvals: List[List[float]],
                  xlow: int = 0,
                  xhigh: int = 0,
                  ylow: int = 0,
                  yhigh: int = 0):

    figure, axis = plt.subplots(2, 3)
    figure.suptitle(supertitle, fontsize = 16)
    axis[0, 0].plot(xvals, yvals[0])
    axis[0, 0].set_title(plot_titles[0])
    axis[0, 0].set_xlabel(xlabel)
    axis[0, 0].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[0, 0].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[0, 0].set_ylim(ylow, yhigh)

    axis[0, 1].plot(xvals, yvals[1])
    axis[0, 1].set_title(plot_titles[1])
    axis[0, 1].set_xlabel(xlabel)
    axis[0, 1].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[0, 1].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[0, 1].set_ylim(ylow, yhigh)

    axis[1, 0].plot(xvals, yvals[2])
    axis[1, 0].set_title(plot_titles[2])
    axis[1, 0].set_xlabel(xlabel)
    axis[1, 0].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[1, 0].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[1, 0].set_ylim(ylow, yhigh)

    axis[1, 1].plot(xvals, yvals[3])
    axis[1, 1].set_title(plot_titles[3])
    axis[1, 1].set_xlabel(xlabel)
    axis[1, 1].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[1, 1].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[1, 1].set_ylim(ylow, yhigh)

    axis[1, 2].plot(xvals, yvals[4])
    axis[1, 2].set_title(plot_titles[4])
    axis[1, 2].set_xlabel(xlabel)
    axis[1, 2].set_ylabel(ylabel)
    if xlow != xhigh:
        axis[1, 2].set_xlim(xlow, xhigh)
    if ylow != yhigh:
        axis[1, 2].set_ylim(ylow, yhigh)
