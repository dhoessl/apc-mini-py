from setuptools import setup, find_packages

setup(
    name="akai_pro_py",
    version="0.3.3-rc1",
    description=(
        "A simple library for interfacing with the Akai Professional series "
        "of MIDI controllers"
    ),
    url="https://github.com/dhoessl/apc-mini-py",
    author="Secret and Lewis L. Foster, Dominic Hößl",
    author_email=(
        "Secret <unknown>, Lewis L. Foster <lewis@sniff122.tech>, "
        "Dominic Hößl <dhoessl@dhoessl.de>"
    ),
    license="",
    packages=find_packages(exclude=["examples"]),
    install_requires=[
        "mido",
        "python-rtmidi",
        "asyncio"
    ],
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
    ],
)
