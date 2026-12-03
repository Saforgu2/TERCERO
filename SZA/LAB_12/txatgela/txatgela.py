#!/usr/bin/env python3

from twisted.protocols.basic import LineReceiver
from twisted.internet.protocol import Factory
from twisted.internet import reactor

MAX_USERS = 100
MAX_MSG_LENGTH = 255
MAX_USER_LENGTH = 16
PORT = 50001

ERR_UNKNOWN = '0'
ERR_FULL = '1'
ERR_FORBIDDEN = '2'
ERR_LONG = '3'
ERR_ALREADY_USED = '4'
ERR_MSG_LONG = '5'

forbidden_chars = [' ']

class ChatProtocol(LineReceiver):
    def __init__(self, factory):
        self.factory = factory
        self.name = None
    
    def connectionMade(self):
        #IKASLEAK BETETZEKO
        if len(self.factory.protocols) >= MAX_USERS:
            self.sendLine(('-' + ERR_FULL).encode('utf8'))
            self.transport.loseConnection()

        mezua = 'USR' + ' '.join(self.factory.protocols)
        self.sendLine(mezua.encode('utf8'))
        return

    def connectionLost(self, reason):
        #IKASLEAK BETETZEKO
        if self.name is not None:
            del self.factory.protocols[self.name]
            for erab in self.factory.protocols.values():
                erab.sendLine(('OUT' + self.name).encode('utf8'))

    
    def lineReceived(self, line):
        #IKASLEAK BETETZEKO
        try:
            jaso = line.decode('utf8')
            if jaso.startswith('NME'):
                izena = jaso[3:]
                if not izena or any(c in izena.lower() for c in forbidden_chars):
                    self.sendLine(('-' + ERR_FORBIDDEN).encode('utf8'))
                elif len(izena) > MAX_USER_LENGTH:
                    self.sendLine(('-' + ERR_LONG).encode('utf8'))
                elif izena in self.factory.protocols:
                    self.sendLine(('-' + ERR_ALREADY_USED).encode('utf8'))
                else:
                    self.sendLine(('+').encode('utf8'))
                    for erab in self.factory.protocols.values():
                        erab.sendLine(('INN' + izena).encode('utf8'))
                    self.name = izena
                    self.factory.protocols[izena] = self
            elif jaso.startswith('MSG'):
                mezua = jaso[3:]
                if len(mezua) > MAX_MSG_LENGTH:
                    self.sendLine(('-' + ERR_MSG_LONG).encode('utf8'))
                else:
                    self.sendLine(('+').encode('utf8'))
                    for erab in self.factory.protocols.values():
                        temp = 'MSG' + self.name + ' ' + mezua
                        erab.sendLine(temp.encode('utf8'))
            else:
                self.sendLine(('-' + ERR_UNKNOWN).encode('utf8'))

        except UnicodeDecodeError:
            self.sendLine(('-' + ERR_UNKNOWN).encode('utf8'))

class ChatFactory(Factory):
    def __init__(self):
        self.protocols = {}

    def buildProtocol(self, addr):
        return ChatProtocol(self)

if __name__ == "__main__":
	reactor.listenTCP(PORT, ChatFactory())
	reactor.run()
