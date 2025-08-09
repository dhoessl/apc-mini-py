# apc-pro-py
Interface with Midi controllers using python

# Supported controllers
* AKAI APC Mini
* AKAI APC Mini mk2
* MIDI Mix


# Install:
Requires [mido](https://github.com/mido/mido) and asyncio *(will be automatically be installed with pip)*

To install, simply run:
```
pip3 install -U git+https://github.com/dhoessl/apc-mini-py 
```

# Usage:

See the examples folder

# ToDo:
## MIDI Mix "Send All" Button
Since the Send All Button can not be customized and pressing it by accident may harm the running program it might
be a good idea to add some toggleable saveguard to disable the sendall function.
Maybe this is a task for the program calling this object but it will be noted here too.
