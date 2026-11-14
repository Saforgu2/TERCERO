#!/usr/bin/env python3

import socket
import time

# Zehaztu SMTP zerbitzariaren izena/helbidea eta portua
SMTP_HELB = '158.227.106.12'
SMTP_PORT = 25
ZERB_HELB = (SMTP_HELB, SMTP_PORT)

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

if __name__ == "__main__":
	s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	
	"""IKASLEAK BETETZEKO:
	TCP konexioa ireki.
	SMTP saioa hasi (HELO).
	"""
	
	s.connect(ZERB_HELB)
	jaso = recvline(s)
	mezua = jaso.decode('ascii')
	if not mezua.startswith('220'):
		exit(1)

	mezua = '{} {}\r\n'.format('HELO', 'makinaSZA').encode('ascii')
	s.sendall(mezua)
	jaso = recvline(s).decode('ascii')
	if not jaso.startswith('250'.encode('ascii')):
		exit(1)

	"""IKASLEAK BETETZEKO:
	Erabiltzaileari eskatu:
		· Jatorrizko posta helbidea.
		· Helburuko posta helbidea.
		· Mezuaren gaia
		· Mezuaren gorputza
	Osatu mezua jasotako informazioarekin.
	"""

	jatorrizko_h = input('Idatzi jatorrizko posta helbidea: ')
	s.sendall('{} {}\r\n'.format('MAIL FROM:', jatorrizko_h).encode('ascii'))
	jaso = recvline(s).decode('ascii')
	if not jaso.startswith('250'.encode('ascii')):
		exit(1)

	helburuko_h = input('Idatzi helburuko posta helbidea: ')
	s.sendall('{} {}\r\n'.format('RCPT TO:', helburuko_h).encode('ascii'))
	jaso = recvline(s).decode('ascii')
	if not jaso.startswith('250'.encode('ascii')):
		exit(1)

	gaia = input('Idatzi mezuaren gaia: ')
	mezua = input('Idatzia mezua: ')

	s.sendall('{}\r\n'.format('DATA').encode('ascii'))
	jaso recvline(s).decode('ascii')
	if not jaso.startswith('354'.encode('ascii')):
		exit(1)

	data = 'From: {}\r\nTo: {}\r\nSubject: {}\r\nDate: {}\r\n\r\n{}\r\n.\r\n'.format(jatorrizko_h, helburuko_h, gaia, time.strftime('%Y-%M-%D %H:%M:%S'), mezua).encode('ascii')
	s.sendall(data)
	jaso = recvline(s).decode('ascii')
	if not jaso.startswith('250'.encode('ascii')):
		exit(1)

	"""IKASLEAK BETETZEKO:
	Bidali mezua zerbitzariari.
	"""

	"""IKASLEAK BETETZEKO:
	SMTP saioa eta TCP konexioa itxi.
	"""
	mezua = '{}\r\n'.format('QUIT').encode('ascii')
	s.sendall(mezua)
	jaso = recvline(s).decode('ascii')
	if not jaso.startswith('221'.encode('ascii')):
		exit(1)
	s.close()


