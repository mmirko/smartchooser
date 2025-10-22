#! /usr/bin/env python3

# Use docopt to parse command line options
"""
Usage: smartchooser.py [options]

Options:
  -h --help     Show this help message.
  --version     Show version.
  --config FILE Path to config file.
"""	
from docopt import docopt
import sys
import os
import subprocess
from multiprocessing import Process

def run_example(config, choice):
	"""
	Run the example command specified in the config.
	"""
	with open('running.txt', 'w') as f:
		f.write(choice)

	example = config['entries'][choice]

	for cmd in example['runcommands']:
		try:
			subprocess.run(cmd, text=True, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)
		except Exception as e:
			print(f"Error running command {cmd}: {e}")

	if os.path.exists('flashing.txt'):
		os.remove('flashing.txt')

def monitor_example(config, choice):
	"""
	Run the example command specified in the config.
	"""
	with open('running.txt', 'w') as f:
		f.write(choice)

	example = config['entries'][choice]

	with open('flashing.txt', 'w') as f:
		f.write('flashing')

	ind = "\\"
	while True:
		if ind == "|":
			ind = "/"
		elif ind == "/":
			ind = "-"
		elif ind == "-":
			ind = "\\"
		elif ind == "\\":
			ind = "|"

		if os.path.exists('flashing.txt'):
			whiptail_cmd = 'whiptail --title "Flashing Example" --msgbox "Flashing example: {}  {}" 10 60'.format(example['description'],ind)
			cmd = ['/bin/bash', '-c', whiptail_cmd]
			try:
				subprocess.run(cmd, text=True, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr, timeout=1)
			except:
				pass
		else:
			break

	whiptail_cmd = 'whiptail --title "Flashing Example" --msgbox "Flashing complete" 10 60'
	cmd = ['/bin/bash', '-c', whiptail_cmd]
	try:
		subprocess.run(cmd, text=True, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)
	except:
		pass

	sys.exit(0)

def chosen(config, choice, prompt="What do you want to do?"):
	options = ["Run the example", "Back to menu"]
	example=config['entries'][choice]
	os.remove('choice.txt') 
	whiptail_cmd = 'whiptail --title "Example {}" --menu "{}" 20 78 10'.format(example['name'], prompt)

	for i, option in enumerate(options):
		whiptail_cmd += ' "{}" "{}"'.format(i+1, option)
	whiptail_cmd += ' 2> choice.txt'

	cmd = ['/bin/bash', '-c', whiptail_cmd]

	showcmd = config['entries'][choice].get('showcommand', None)
	try:
		p = subprocess.Popen(showcmd, shell=True)
		
	except Exception as e:
		print(f"Error running showcommand: {e}")
		return None
	
	try:
		result = subprocess.run(cmd, text=True, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)
		if result.returncode == 0:
			with open('choice.txt', 'r') as f:
				choice_index = int(f.read().strip()) - 1
				if choice_index == 0:
					p1 = Process(target=run_example, args=(config, choice))
					p2 = Process(target=monitor_example, args=(config, choice))
					p1.start()
					p2.start()
					p1.join()
					p2.join()
				else:
					return None
	
	except Exception as e:
		print(f"Error running whiptail: {e}")
		return None

def chooser(config, prompt="Choose an example:"):
	"""
	Display a list of options using whiptail and return the selected option.
	"""
	if 'showcommand' in config:
		shocmd = config['showcommand']
		try:
			subprocess.run(shocmd, shell=True)
		except Exception as e:
			print(f"Error running showcommand: {e}")
			return None
	elif os.path.exists('running.txt'):
		with open('running.txt', 'r') as f:
			running_example = f.read().strip()
			example=config['entries'][running_example]
			running_info= f"Currently running: {example['name']}\n{example['description']}\n"
			prompt = f"{running_info}"+"\n\n"+prompt

			shocmd = example.get('showcommand', None)
			try:
				subprocess.run(shocmd, shell=True)
			except Exception as e:
				print(f"Error running showcommand: {e}")
				return None

	if os.path.exists('choice.txt'): os.remove('choice.txt')
	options = [f"{value['name']}: {value['description']}" for key, value in config['entries'].items()]
	whiptail_cmd = 'whiptail --title "Example Chooser" --menu "{}" 20 78 7'.format(prompt)
	for i, option in enumerate(options):
		whiptail_cmd += ' "{}" "{}"'.format(i+1, option)
	whiptail_cmd += ' 2> choice.txt'

	cmd = ['/bin/bash', '-c', whiptail_cmd]

	try:
		result = subprocess.run(cmd, text=True, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr)
		if result.returncode == 0:
			with open('choice.txt', 'r') as f:
				choice_index = int(f.read().strip()) - 1
				if 0 <= choice_index < len(options):
					selected_key = options[choice_index].split(":")[0]
					return selected_key
				else:
					return None
		else:
			sys.exit(0)
	
	except Exception as e:
		print(f"Error running whiptail: {e}")
		return None

def main():
	args = docopt(__doc__, version='Smart Chooser 1.0')
	config_file = args['--config'] if args['--config'] else 'config.json'
	if not os.path.isfile(config_file):
		print(f"Config file {config_file} does not exist.")
		sys.exit(1)

	# Load configuration
	import json
	with open(config_file, 'r') as f:
		config = json.load(f)

	while True:	
		choice = chooser(config)
		if (choice is not None) and (choice in config['entries']):
			chosen(config, choice)

if __name__ == "__main__":
	main()    
