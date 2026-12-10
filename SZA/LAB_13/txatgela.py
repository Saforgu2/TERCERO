#!/usr/bin/env python3

from twisted.protocols.basic import LineReceiver
from twisted.internet.protocol import Factory
from twisted.internet import reactor
from OpenSSL import SSL
from twisted.internet import ssl

PORT = 50001
MAX_USERS = 100
MAX_MSG_LENGTH = 255
MAX_USER_LENGTH = 16

class ChatProtocol(LineReceiver):
    def __init__(self, factory):
        self.factory = factory
        self.name = None

    def connectionMade(self):
        if len(self.factory.protocols) == MAX_USERS:
            self.sendLine(b"-1")
            self.transport.loseConnection()
        else:
            self.timer = reactor.callLater(5, self.sendNOP)
            userlist = " ".join(self.factory.protocols.keys()).encode("utf-8")
            ftr = "FTR0 1 1 1".encode('utf8')
            self.sendLine(ftr)
            self.sendLine(b"USR" + userlist)

    def connectionLost(self, reason):
        if self.name:
            del self.factory.protocols[self.name]
            self.broadcastMessage("OUT" + self.name)

    def lineReceived(self, line):
        if self.name:
            self.timer.reset(5)

        line = line.decode("utf-8")

        if line.startswith("NME") and not self.name:
            name = line[3:]
            if " " in name:
                self.sendLine(b"-2")
            elif len(name) > MAX_USER_LENGTH:
                self.sendLine(b"-3")
            elif name in self.factory.protocols.keys():
                self.sendLine(b"-4")
            else:
                self.name = name
                self.factory.protocols[self.name] = self
                self.broadcastMessage("INN" + self.name)
                self.sendLine(b"+")
        elif line.startswith("MSG") and self.name:
            message = line[3:]
            if len(message) > MAX_MSG_LENGTH:
                self.sendLine(b"-5")
            else:
                with open("censored.txt", "r") as f:
                    for hitza in f:
                        hitza = hitza.strip()
                        if hitza in message:
                            message = message.replace(hitza, "#" * len(hitza))

                message = "MSG{} {}".format(self.name, message)
                self.broadcastMessage(message)
                self.sendLine(b"+")
        elif line.startswith("WRT") and self.name:
            self.broadcastMessage("WRT" + self.name)
        elif line.startswith("TLS") and self.name:
            self.sendLine("+".encode("utf8"))
            self.transport.startTLS(self.factory.ctx, self.factory)
        else:
            self.sendLine(b"-0")

    def broadcastMessage(self, message):
        for protocol in self.factory.protocols.values():
            if protocol != self:
                protocol.sendLine(message.encode("utf-8"))

    def sendNOP(self):
        self.sendLine("NOP".encode("utf8"))
        self.timer = reactor.callLater(5, self.sendNOP)

class ServerTLSContext(ssl.DefaultOpenSSLContextFactory):
    def __init__(self, *args, **kw):
        kw['sslmethod'] = SSL.TLSv1_2_METHOD
        ssl.DefaultOpenSSLContextFactory.__init__(self, *args, **kw)

class ChatFactory(Factory):
    def __init__(self):
        self.protocols = {}
        self.ctx = ServerTLSContext(privateKeyFileName='cert.key',certificateFileName='cert.crt')

    def buildProtocol(self, addr):
        return ChatProtocol(self)

if __name__ == "__main__":
	reactor.listenTCP(PORT, ChatFactory())
	reactor.run()
