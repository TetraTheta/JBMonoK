#!/usr/bin/env ffpython
import argparse
import logging
import os
import re
import shutil
import subprocess
import sys
import traceback
import zipfile
from argparse import RawTextHelpFormatter
from pathlib import Path

# FontForge imports are moved to VARIABLE

###############
#    CLASS    #
###############


class CustomLogFormatter(logging.Formatter):
	LEVELS = {
		logging.DEBUG: '\033[0;37m',	# White/Light Gray
		logging.INFO: '\033[0;36m',	# Cyan
		logging.WARNING: '\033[0;33m',	# Yellow
		logging.ERROR: '\033[0;31m',	# Red
		logging.CRITICAL: '\033[0;31;1m',	# Bright Red
	}

	ANSI_ESCAPE_REGEX = re.compile(r'\x1b\[[0-9;]*m')

	def __init__(self, fmt=None, datefmt=None, style='%', use_color=True):
		super().__init__(fmt, datefmt, style)	# type: ignore
		self.use_color = use_color

	def format(self, record: logging.LogRecord):
		level_name = record.levelname
		if self.use_color:
			color = self.LEVELS.get(record.levelno, '\033[0m')
			colored_level_name = f'{color}[{level_name}]\033[0m'
			record.levelname = colored_level_name
		else:
			level_name = f'[{level_name}] '
		formatted_message = super().format(record)
		record.levelname = level_name
		if not self.use_color:
			formatted_message = self.ANSI_ESCAPE_REGEX.sub('', formatted_message)
		return formatted_message


class CustomHelpFormatter(RawTextHelpFormatter):
	def __init__(self, prog):
		width = max(80, shutil.get_terminal_size().columns - 2)
		super().__init__(prog, width=width)


##################
#    VARIABLE    #
##################

DL_BIN = None
if shutil.which('wget') is not None:
	DL_BIN = 'wget'
elif shutil.which('curl') is not None:
	DL_BIN = 'curl'

URL_DL_JBM = r'https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip'
URL_DL_D2C = r'https://github.com/naver/d2codingfont/releases/download/VER1.3.2/D2Coding-Ver1.3.2-20180524.zip'
URL_DL_NFP = r'https://github.com/ryanoasis/nerd-fonts/releases/latest/download/FontPatcher.zip'

log = logging.getLogger()
log.setLevel(logging.DEBUG)
log_handler = logging.StreamHandler()
log_handler.setFormatter(CustomLogFormatter(fmt='%(levelname)s %(message)s', use_color=True))
file_handler = logging.FileHandler('./log.log')
file_handler.setFormatter(CustomLogFormatter(fmt='%(levelname)s %(message)s', use_color=False))
if not log.handlers:
	log.addHandler(log_handler)
	log.addHandler(file_handler)

try:
	import fontforge
	import psMat
except ImportError:
	log.critical("'fontforge' and 'psMat' packages are not found.")
	log.critical("Please run this script with Python provided with FontForge. (e.g. 'fontforge -script main.py')")
	exit(1)

####################
#    DEFINITION    #
####################
SKEW_RAD = 0.20

ROOT = Path(os.path.dirname(__file__))
ASSETS = ROOT / 'assets'
ASSETS_JBM = ASSETS / 'jetbrains-mono'
ASSETS_D2C = ASSETS / 'd2-coding'
ASSETS_NFP = ASSETS / 'nerd-font-patcher'
MERGED = ROOT / 'merged'
OUT = ROOT / 'out'

# fmt: off
MAPPINGS = [
	# JetBrainsMono (ligature variant uses D2Coding ligature)
	('JetBrainsMono-Bold.ttf', 'D2Coding ligature-Bold.ttf', 'JBMonoK-Bold.ttf', 'JBMonoK', 'Bold'),
	('JetBrainsMono-BoldItalic.ttf', 'D2Coding ligature-Bold.ttf', 'JBMonoK-BoldItalic.ttf', 'JBMonoK', 'BoldItalic'),
	('JetBrainsMono-ExtraBold.ttf', 'D2Coding ligature-Bold.ttf', 'JBMonoK-ExtraBold.ttf', 'JBMonoK', 'ExtraBold'),
	('JetBrainsMono-ExtraBoldItalic.ttf', 'D2Coding ligature-Bold.ttf', 'JBMonoK-ExtraBoldItalic.ttf', 'JBMonoK', 'ExtraBoldItalic'),
	('JetBrainsMono-ExtraLight.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-ExtraLight.ttf', 'JBMonoK', 'ExtraLight'),
	('JetBrainsMono-ExtraLightItalic.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-ExtraLightItalic.ttf', 'JBMonoK', 'ExtraLightItalic'),
	('JetBrainsMono-Italic.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-Italic.ttf', 'JBMonoK', 'Italic'),
	('JetBrainsMono-Light.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-Light.ttf', 'JBMonoK', 'Light'),
	('JetBrainsMono-LightItalic.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-LightItalic.ttf', 'JBMonoK', 'LightItalic'),
	('JetBrainsMono-Medium.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-Medium.ttf', 'JBMonoK', 'Medium'),
	('JetBrainsMono-MediumItalic.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-MediumItalic.ttf', 'JBMonoK', 'MediumItalic'),
	('JetBrainsMono-Regular.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-Regular.ttf', 'JBMonoK', 'Regular'),
	('JetBrainsMono-SemiBold.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-SemiBold.ttf', 'JBMonoK', 'SemiBold'),
	('JetBrainsMono-SemiBoldItalic.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-SemiBoldItalic.ttf', 'JBMonoK', 'SemiBoldItalic'),
	('JetBrainsMono-Thin.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-Thin.ttf', 'JBMonoK', 'Thin'),
	('JetBrainsMono-ThinItalic.ttf', 'D2Coding ligature-Regular.ttf', 'JBMonoK-ThinItalic.ttf', 'JBMonoK', 'ThinItalic'),
	# JetBrainsMonoNL (non-ligature variant uses D2Coding non-ligature)
	('JetBrainsMonoNL-Bold.ttf', 'D2Coding-Bold.ttf', 'JBMonoKNL-Bold.ttf', 'JBMonoK NL', 'Bold'),
	('JetBrainsMonoNL-BoldItalic.ttf', 'D2Coding-Bold.ttf', 'JBMonoKNL-BoldItalic.ttf', 'JBMonoK NL', 'BoldItalic'),
	('JetBrainsMonoNL-ExtraBold.ttf', 'D2Coding-Bold.ttf', 'JBMonoKNL-ExtraBold.ttf', 'JBMonoK NL', 'ExtraBold'),
	('JetBrainsMonoNL-ExtraBoldItalic.ttf', 'D2Coding-Bold.ttf', 'JBMonoKNL-ExtraBoldItalic.ttf', 'JBMonoK NL', 'ExtraBoldItalic'),
	('JetBrainsMonoNL-ExtraLight.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-ExtraLight.ttf', 'JBMonoK NL', 'ExtraLight'),
	('JetBrainsMonoNL-ExtraLightItalic.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-ExtraLightItalic.ttf', 'JBMonoK NL', 'ExtraLightItalic'),
	('JetBrainsMonoNL-Italic.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-Italic.ttf', 'JBMonoK NL', 'Italic'),
	('JetBrainsMonoNL-Light.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-Light.ttf', 'JBMonoK NL', 'Light'),
	('JetBrainsMonoNL-LightItalic.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-LightItalic.ttf', 'JBMonoK NL', 'LightItalic'),
	('JetBrainsMonoNL-Medium.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-Medium.ttf', 'JBMonoK NL', 'Medium'),
	('JetBrainsMonoNL-MediumItalic.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-MediumItalic.ttf', 'JBMonoK NL', 'MediumItalic'),
	('JetBrainsMonoNL-Regular.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-Regular.ttf', 'JBMonoK NL', 'Regular'),
	('JetBrainsMonoNL-SemiBold.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-SemiBold.ttf', 'JBMonoK NL', 'SemiBold'),
	('JetBrainsMonoNL-SemiBoldItalic.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-SemiBoldItalic.ttf', 'JBMonoK NL', 'SemiBoldItalic'),
	('JetBrainsMonoNL-Thin.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-Thin.ttf', 'JBMonoK NL', 'Thin'),
	('JetBrainsMonoNL-ThinItalic.ttf', 'D2Coding-Regular.ttf', 'JBMonoKNL-ThinItalic.ttf', 'JBMonoK NL', 'ThinItalic'),
]
# fmt: on

#######################
#    METHOD - FILE    #
#######################


def download_file(url: str, dst: Path):
	res = 1
	if DL_BIN == 'wget':
		res = subprocess.call([DL_BIN, '--trust-server-names', '--no-check-certificate', '-O', str(dst), url])
	elif DL_BIN == 'curl':
		res = subprocess.call([DL_BIN, '-s', '-L', '-f', '-o', str(dst), url])
	else:
		raise FileNotFoundError('Downloader binary not found')
	if res == 0:
		log.info(f"Download successful for '{url}'")
	else:
		log.error(f"Download failed for '{url}'")


def extract_files(zip_path: Path, target_path: Path, file_map: list[tuple[str, str]], cleanup_dirs: list[str]):
	target_path.mkdir(parents=True, exist_ok=True)
	try:
		with zipfile.ZipFile(zip_path, 'r') as zip:
			namelist = set(zip.namelist())
			for i_path, f_name in file_map:
				if i_path in namelist:
					log.debug(f'Extracting {i_path} to {f_name}')
					zip.extract(i_path, target_path)
					e_path = target_path / i_path
					f_path = target_path / f_name
					e_path.rename(f_path)
				else:
					log.error(f"'{i_path}' not found in '{zip_path.name}'")
		for dir in cleanup_dirs:
			shutil.rmtree(target_path / dir, ignore_errors=True)
	except Exception as e:
		log.error(f'An error occured during {zip_path.name} extraction: {e}')


def run_nerd_patcher(patcher_path: Path, input_font: Path, output_dir: Path, name_override: str):
	cmd = [
		sys.executable,
		'-u',
		str(patcher_path),
		'--name',
		name_override,
		'--outputdir',
		str(output_dir),
		str(input_font),
	]
	log.info(f'Running Nerd Font Patcher: "{" ".join([str(x) for x in cmd])}"')
	res = subprocess.run(cmd, check=True)
	if res.returncode != 0:
		log.error(f'Nerd Font Patcher failed for {input_font}')


#######################
#    METHOD - FONT    #
#######################

def prettify_style_name(style_suffix: str) -> str:
	return style_suffix[:-6] + ' Italic' if len(style_suffix[:-6]) > 0 else 'Italic'


def process_pair(jbm_file: str, d2c_file: str, out_file: str, family_name: str, style_suffix: str):
	jbm_path = ASSETS_JBM / jbm_file
	d2c_path = ASSETS_D2C / d2c_file
	out_path = MERGED / out_file
	if not jbm_path.exists():
		log.error(f'Missing JetBrainsMono source: {jbm_path.name}')
		return
	if not d2c_path.exists():
		log.error(f'Missing D2Coding source: {d2c_path.name}')
		return
	log.info(f'Processing: [{jbm_path.name}] + [{d2c_path.name}] => [{out_path.name}]')
	jbm = fontforge.open(str(jbm_path))
	d2c = fontforge.open(str(d2c_path))
	is_italic = 'Italic' in style_suffix
	for start, end in [(0x3131, 0x318E), (0xAC00, 0xD7A3)]:
		for codepoint in range(start, end + 1):
			# check if codepoint is present in D2Coding
			try:
				g = d2c[codepoint]
			except Exception:
				log.debug(f'Glyph {hex(codepoint)} of D2Coding is not present')
				continue
			# use worthy glyph only
			if not g.isWorthOutputting():
				log.debug(f'Glyph {hex(codepoint)} of D2Coding is not worthy')
				continue
			# copy to FontForge clipboard
			try:
				d2c.selection.select(('unicode', codepoint))	# type: ignore
				d2c.copy()
			except Exception:
				log.debug(f'Failed to select glyph {hex(codepoint)} of D2Coding')
				continue
			# paste into JetBrains Mono
			jbm.selection.select(('unicode', codepoint))	# type: ignore
			jbm.paste()
			if is_italic:
				try:
					jbm.selection.select(('unicode', codepoint))	# type: ignore
					jbm.transform(psMat.skew(SKEW_RAD))
				except Exception:
					log.debug(f'Failed to make glyph {hex(codepoint)} italic')
					pass
	style_pretty = prettify_style_name(style_suffix)
	jbm.familyname = family_name
	jbm.fullname = f'{family_name} {style_pretty}'.strip()
	jbm.fontname = f'{family_name.replace(" ", "")}-{style_suffix}'
	weight_map = {
		'Thin': 100,
		'ExtraLight': 200,
		'Light': 300,
		'Regular': 400,
		'Medium': 500,
		'SemiBold': 600,
		'Bold': 700,
		'ExtraBold': 800,
	}
	base_token = style_suffix.replace('Italic', '')
	if base_token in weight_map:
		try:
			jbm.os2_weight = weight_map[base_token]
		except Exception:
			log.debug('Failed to set weight of font')
			pass
	try:
		jbm.generate(str(out_path))
		log.info(f'Created merged font: {out_path.name}')
	except Exception as e:
		log.error(f'Failed to create merged font: {out_path.name}: {e}')
		log.error(traceback.format_exc())
	finally:
		try:
			jbm.close()
			d2c.close()
		except Exception:
			pass


#################
#    COMMAND    #
#################


def command_all():
	command_setup()
	command_build()
	pass


def command_setup():
	jbm_zip = ASSETS / 'jbm.zip'
	d2c_zip = ASSETS / 'd2c.zip'
	nfp_zip = ASSETS / 'nfp.zip'
	# download
	log.info('Downloading JetBrains Mono')
	download_file(URL_DL_JBM, jbm_zip)
	log.info('Downloading D2Coding')
	download_file(URL_DL_D2C, d2c_zip)
	log.info('Downloading Nerd Font Patcher')
	download_file(URL_DL_NFP, nfp_zip)
	# extract
	jbm_list = []
	for suffix in ['', 'NL']:
		for style in [
			'Bold',
			'BoldItalic',
			'ExtraBold',
			'ExtraBoldItalic',
			'ExtraLight',
			'ExtraLightItalic',
			'Italic',
			'Light',
			'LightItalic',
			'Medium',
			'MediumItalic',
			'Regular',
			'SemiBold',
			'SemiBoldItalic',
			'Thin',
			'ThinItalic',
		]:
			filename = f'JetBrainsMono{suffix}-{style}.ttf'
			filepath = f'fonts/ttf/{filename}'
			jbm_list.append((filepath, filename))
	d2c_list = [
		('D2Coding/D2Coding-Ver1.3.2-20180524.ttf', 'D2Coding-Regular.ttf'),
		('D2Coding/D2CodingBold-Ver1.3.2-20180524.ttf', 'D2Coding-Bold.ttf'),
		('D2CodingLigature/D2Coding-Ver1.3.2-20180524-ligature.ttf', 'D2Coding ligature-Regular.ttf'),
		('D2CodingLigature/D2CodingBold-Ver1.3.2-20180524-ligature.ttf', 'D2Coding ligature-Bold.ttf'),
	]
	log.info('Extracting JetBrains Mono ZIP')
	extract_files(jbm_zip, ASSETS_JBM, jbm_list, ['fonts'])
	log.info('Extracting D2Coding ZIP')
	extract_files(d2c_zip, ASSETS_D2C, d2c_list, ['D2Coding', 'D2CodingLigature'])
	log.info('Extracting Nerd Font Patcher ZIP')
	ASSETS_NFP.mkdir(parents=True, exist_ok=True)
	try:
		with zipfile.ZipFile(nfp_zip, 'r') as zip:
			zip.extractall(ASSETS_NFP)
	except Exception as e:
		log.error(f'An error occured during Nerd Font Patcher ZIP extraction: {e}')


def command_build():
	if fontforge is None or psMat is None:
		log.critical("Required packages ['fontforge', 'psMat'] are missing.")
		log.critical("run this script with Python provided with FontForge. (e.g. 'fontforge -script main.py')")
		return
	for jbm, d2c, out, fn, ss in MAPPINGS:
		process_pair(jbm, d2c, out, fn, ss)
	for ttf in sorted(MERGED.glob('JBMonoK*.ttf')):
		family_override = ttf.stem
		try:
			run_nerd_patcher(ASSETS_NFP / 'font-patcher', ttf, OUT, family_override)
		except Exception:
			log.error(f'Failed to patch {ttf.name}')
			log.error(traceback.format_exc())
	pass


def command_clean():
	log.info('Cleaning downloaded Assets')
	shutil.rmtree(ASSETS, ignore_errors=True)
	log.info('Cleaning merged fonts')
	shutil.rmtree(MERGED, ignore_errors=True)
	log.info('Cleaning patched fonts')
	shutil.rmtree(OUT, ignore_errors=True)


def main():
	parser = argparse.ArgumentParser(description='JBMonoK Builder', formatter_class=CustomHelpFormatter)
	parser.add_argument(
		'-l',
		'--loglevel',
		default='INFO',
		help='Set logging level',
		choices=['NOTSET', 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
	)
	subparser = parser.add_subparsers(dest='command', required=True)
	subparser.add_parser('all', help='Automatically setup and build JBMonoK')
	subparser.add_parser('setup', help='Download required files from internet and extract them')
	subparser.add_parser('build', help='Build JBMonoK')
	subparser.add_parser('clean', help='Remove all downloaded and generated files')
	args = parser.parse_args()
	level_name = args.loglevel.upper()
	if level_name not in ['NOTSET', 'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']:
		parser.error(f'Invalid log level: {args.loglevel}')
	log.setLevel(getattr(logging, level_name))
	if args.command == 'all':
		command_all()
	elif args.command == 'setup':
		command_setup()
	elif args.command == 'build':
		command_build()
	elif args.command == 'clean':
		command_clean()
	else:
		# This line won't be called, but in case of 'escape'...
		parser.print_help()


if __name__ == '__main__':
	main()
