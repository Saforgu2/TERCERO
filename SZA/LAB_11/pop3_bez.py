#!/usr/bin/env python3

import socket
import getpass
import ssl

# Zehaztu POP zerbitzariaren izena/helbidea eta portua
POP_HELB = 'dif-mail26.ehu.es'
POP_PORT = 995
ZERB_HELB = (POP_HELB, POP_PORT)

def recvline(s, removeEOL = True):
	"""s socketetik irakurtzen du lerro jauzi bat (CRLF) jaso arte"""
	line = b''
	CRreceived = False
	while True:
		c = s.recv(1)
		if c == b'':
			raise EOFError('Connection closed by the peer before receiving an EOL.')
		line += c
		if c == b'\r':
			CRreceived = True
		elif c == b'\n' and CRreceived:
			if removeEOL:
				return line[:-2]
			else:
				return line
		else:
			CRreceived = False

if __name__ == '__main__':
	s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

	"""IKASLEAK BETETZEKO:
	TCP konexioa ireki.
	"""

	context = ssl.create_default_context()
	context.load_verify_locations(cafile='ehu-ca.pem')
	context.verify_flags &= ~ssl.VERIFY_X509_STRICT
	ss = context.wrap_socket(s, server_hostname=POP_HELB)
	ss.connect(ZERB_HELB)

	jaso = recvline(ss)
	print(jaso)

	erab = input('Zein da zure buzoiaren erabiltzaile izena? ')
	pasahitza = getpass.getpass('Zein da pasahitza?')
	"""IKASLEAK BETETZEKO:
	Erabiltzailea kautotu.
	"""

	mezua = '{} {}\r\n'.format('USER', erab).encode('ascii')
	ss.sendall(mezua)
	jaso = recvline(ss)
	if jaso.startswith('+OK'.encode('ascii')):
		mezua = '{} {}\r\n'.format('PASS', pasahitza).encode('ascii')
		ss.sendall(mezua)
		jaso = recvline(ss)
		print(jaso)
	
	"""IKASLEAK BETETZEKO:
	· Buzoiko mezu kopurua lortu eta pantailaratu.
	· Menua aurkeztu 3. aukera hautatu arte:
		1. Mezua irakurri
		2. Mezua ezabatu
		3. Saioa itxi eta irten
	"""

	while True:
		mezua = '{} \r\n'.format('STAT').encode('ascii')
		ss.sendall(mezua)
		kop = recvline(ss).decode('ascii').split(' ')[1]
		menua = '''Mezu Kopurua: {}
----------------------------
1. Mezua irakurri
2. Mezua ezabatu
3. Saioa itxi eta irten
----------------------------'''.format(kop)
		print(menua)
		option = int(input('Sartu zure aukera? '))
		if int(option) == 1:
			mezuzenb = input('Zer mezu nahi duzu? ')
			mezua = '{} {}\r\n'.format('RETR', int(mezuzenb)).encode('ascii')
			ss.sendall(mezua)
			mezua = recvline(ss)
			while mezua.decode('ascii') != '.':
				mezua = recvline(ss)
				print(mezua)
		elif option == 2:
			mezuzenb = input('Zer mezu kendu nahi duzu? ')
			mezua = '{} {}\r\n'.format('DELE', int(mezuzenb)).encode('ascii')
			ss.sendall(mezua)
			mezua = recvline(ss).decode('ascii')
			print(mezua)
		elif option == 3:
			mezua = '{} \r\n'.format('QUIT').encode('ascii')
			ss.sendall(mezua)
			mezua = recvline(ss)
			print(mezua)
			break
		else:
			print('Aukera desegokia.')
	ss.close()
