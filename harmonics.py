import numpy as np
import simpleaudio as sa
import matplotlib.pyplot as plt

# Note, turns out simpleaudio doesn't work on the latest versions of Python:
#   https://github.com/hamiltron/py-simple-audio/issues/72
# So when creating a virtual environment, make sure to use Python 3.11 or earlier.

# This puts the graph drawing system (matplotlib) into interactive mode.
plt.ion()

# Prepare the basic layout of the graph. (We'll supply the data to draw later.)
# Written as a function because we'll get to a point where we want to reset
# the thing!
def setup_graph():
    global fix, ax
    fig, ax = plt.subplots()
    ax.set_title("Audio Waveform")
    ax.set_xlabel("Sample Index")
    ax.set_ylabel("Amplitude")
    return fig, ax
setup_graph()



A4_hz = 440
A3_hz = A4_hz / 2
A2_hz = A3_hz / 2
A1_hz = A2_hz / 2

duration = 2

# We can make the computer play a sound by supplying
# a big list of numbers that essentially tell it how
# to move the loudspeaker back and forth. Each number
# in the list is called a 'sample', and it describes
# the speaker position at a particular moment in time.
# A value of 0 means the speaker is at rest, +1 means
# maximum deflection in one direction, and -1 means
# maximum deflection in the other direction.
# We supply 44,100 samples per second, which describes
# the speaker position with enough precision that we
# can reproduce more or less any sound that a human
# can hear. (In practice, physical limitations of the
# speaker prevent perfect reproduction.)
sample_rate = 44100
samples = duration * sample_rate

# This code produces a numpy array with en entry for
# each sample, where the value is the time in seconds
# at that sample. We'll then write code that turns
# this into various sounds.
t = np.linspace(0, duration, int(samples), False)
ax.plot(t)


# In numpy, when you do arithmetic with an array, it
# applies the operation to every element. So this
# builds a new array where each entry is 2π times the
# time in seconds at that sample.
# That's useful for generating a sine wave, because
# if we feed this into the 'sin' function, it will
# produce one complete cycle of the sine wave every
# second.
# (The name 'th' here represents 'theta' (θ), which
# is a common variable name for in maths for things
# that repeat over time.)
# So 'th' will be an array with 44,100 entries per
# second, where the entries go up by 2π every second.
th = t * np.pi * 2

# If we apply the 'sin' to 'th', we get a sine wave
# that cycles every second.)
one_hz_wave = np.sin(th)

# Show the wave on the graph.
# (This will open a separate window, which might be
# hidden behind the one you're looking at, so you
# might need to find it and bring it to the front.)
ax.plot(one_hz_wave)

# One cycle per second (1Hz) is well below the range
# of human hearing. (It's also well below the range
# of most loudspeakers.) To get a sound we can hear,
# we need a higher frequency. It turns out that A1
# is a bit too low for a typical laptop speaker, so
# we'll go with A2.
# The frequency of A2 is 110Hz, which means it cycles
# 110 times per second. We calculated that earlier in
# the A2_hz variable.
# We can get a sine wave a that frequency, by using
# np.sin again like we did again, but instead of just
# passing th, we pass th multiplied by the frequency.
# Again, remember that with numpy arrays, this will
# multiply every entry in 'th' by the frequency, and
# then np.sin will apply the sin function to every
# entry. This will give us the faster sine wave we
# want, although the way it works is a little
# weird: A4_hz * th will go from 0 to 2π × 440 once
# per second. This happens to work because we when
# you feed values that are 'too large' into sin, it
# just wraps around and starts again at 0. So the
# result is a sin wave that oscillates 440 times
# per second.
A2_wave = np.sin(A2_hz * th)
ax.plot(A2_wave)

# OK, the cycles now come so fast that we can't see
# them properly, so let's show another graph and then
# plot just enough samples for 1 cycle:
setup_graph()
samples_one_cycle = int(sample_rate / A2_hz)
ax.plot(t[:samples_one_cycle])
ax.plot(A2_wave[:samples_one_cycle])

# This is a helper function that will play an array
# of samples through the speakers.
def play_wave(wave):
    audio = wave

    # The computer's audio system doesn't actually
    # work with values between -1 and 1. Instead it
    # needs them to be integers between -32768 and
    # 32767 (because reasons). This line converts
    # them to be in that range:
    audio *= 32767 / np.max(np.abs(audio))
    # ...but the audio system needs them to be
    # in a specific binary format, so this next
    # line does that:
    audio = audio.astype(np.int16)

    # Now we're ready to play the sound.
    # (Note, due to the bug in the sound library
    # we're using, this will kill the program
    # the moment it finishes playing, so you
    # need to be on Python 3.11 or earlier for
    # this to work.)
    play_obj = sa.play_buffer(audio, 1, 2, sample_rate)

    # By default, play_buffer returns immediately,
    # letting the system play the sound while our
    # code continues to run. But we don't want that,
    # so sit and wait until the sound finishes playing.
    play_obj.wait_done()

# Now we can play the A2 wave we generated earlier.
play_wave(A2_wave)

# Remove the time offset line - it doesn't
# show much useful at this point.
ax.get_lines()[0].remove()


# Now we're going to play a series of harmonics:
# notes where the frequency is a whole number
# multiple of the 'fundamental frequency' (110Hz
# in this case, that being the frequency of A2).

for harmonic in range(1, 8):
    # Remove the previous line
    ax.get_lines()[-1].remove()
    h = np.sin(A2_hz * th * (harmonic + 1))
    ax.plot(h[:samples_one_cycle])
    play_wave(h)
