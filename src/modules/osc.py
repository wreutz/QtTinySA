#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# SPDX-License-Identifier: GPL-3.0-or-later

"""Open Sound Control (OSC) remote control server for QtTinySA.

The server listens on a UDP socket owned by the Qt event loop, so every OSC handler runs in the GUI thread and may
safely touch Qt widgets.  Message parsing is done by python-osc.

Handlers are registered with map(address, function).  The function is called with the OSC arguments.  If it returns
a list (or tuple), that list is sent back to the sender as an OSC message with the same address."""

import logging

from PySide6 import QtCore, QtNetwork

try:
    from pythonosc.dispatcher import Dispatcher
    from pythonosc.osc_message_builder import OscMessageBuilder
    OSC_AVAILABLE = True
except ImportError:
    OSC_AVAILABLE = False


class OSCServer(QtCore.QObject):
    def __init__(self, host='127.0.0.1', port=9000, reply_port=None, parent=None):
        super().__init__(parent)
        if not OSC_AVAILABLE:
            raise RuntimeError('python-osc is not installed: pip install python-osc')
        self.reply_port = reply_port  # None = reply to the port the message came from
        self.sender = None
        self.dispatcher = Dispatcher()
        self.dispatcher.set_default_handler(self._unknown)
        self.socket = QtNetwork.QUdpSocket(self)
        if not self.socket.bind(QtNetwork.QHostAddress(host), port):
            raise RuntimeError(f'OSC: cannot bind UDP {host}:{port}: {self.socket.errorString()}')
        self.socket.readyRead.connect(self._read)
        logging.info(f'OSC server listening on {host}:{port}')

    def map(self, address, function):
        def handler(addr, *args):
            try:
                reply = function(*args)
            except (TypeError, ValueError, IndexError) as error:
                logging.info(f'OSC: bad arguments for {addr} {args}: {error}')
                return
            if isinstance(reply, (list, tuple)):
                self.send(addr, reply)
        self.dispatcher.map(address, handler)

    def send(self, address, args, target=None):
        target = target or self.sender
        if target is None:
            return
        builder = OscMessageBuilder(address=address)
        for arg in args:
            if isinstance(arg, float):
                builder.add_arg(arg, 'd')  # float64: float32 is only ~0.5 kHz accurate at 6 GHz
            else:
                builder.add_arg(arg)
        host, port = target
        self.socket.writeDatagram(builder.build().dgram, QtNetwork.QHostAddress(host), port)

    def close(self):
        self.socket.close()

    def _read(self):
        while self.socket.hasPendingDatagrams():
            datagram = self.socket.receiveDatagram()
            host = datagram.senderAddress().toString()
            port = self.reply_port or datagram.senderPort()
            self.sender = (host, port)
            data = bytes(datagram.data())
            try:
                self.dispatcher.call_handlers_for_packet(data, self.sender)
            except Exception as error:  # never let a malformed packet take down the GUI
                logging.info(f'OSC: could not handle packet from {host}: {error}')

    def _unknown(self, address, *args):
        logging.info(f'OSC: unknown address {address} {args}')
