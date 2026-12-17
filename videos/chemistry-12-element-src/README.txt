footage.mp4 and voice.wav are not committed: rebuild them from the original WhatsApp video (fps=30, scale 1080x1920; voice: highpass/afftdn/acompressor/loudnorm).
Audio: python3 tools/synth_aman.py <proj> <ticks> <total> <shutter-times> (values printed by gen_chem.py).
