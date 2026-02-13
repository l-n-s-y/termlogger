import subprocess
from threading import Thread
from queue import Queue,Empty
import signal
import os
import re
import sys
import datetime

get_next_slice = lambda arr,key: arr[arr.index(key)+1]

def execute(cmd):
    return subprocess.run(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=os.getcwd(),
    )

def main(outfile):
    #stdout_queue = Queue()
    stdin_queue = Queue()

    #stdin_reader = Thread(target=get_command_input,args=(cmd.stdin,stdin_queue),daemon=True)

    path_regex = r"\nC:[/\\].*>"

    first_out = execute(["cmd.exe"]).stdout.decode('utf-8')
    first_out = re.sub(path_regex,"",first_out) # remove C:/...> prompt
    print(first_out)
    with open(outfile,"a") as f:
        f.write(first_out+"\n")
    while True:
        #if not stdin_reader.is_alive():
        #    stdin_reader.start()

        try:
            #stdin = stdin_queue.get_nowait()
            stdin = input((prompt:="[LOG] "+os.getcwd()+">"))
            if stdin == "exit": 
                break

            command = stdin.split(" ")

            if "cd" in command:
                try:
                    dest_directory = get_next_slice(command,"cd")
                    os.chdir(dest_directory)
                except:
                    print(os.getcwd())
                    
                continue


            result = execute(command)
            stdout = result.stdout.decode('utf-8')
            stderr = result.stderr.decode('utf-8')

            """with open(outfile,"a") as f:
                f.write("COMMAND: "+stdin+"\n")

            if stdout!="":
                print(stdout)
                with open(outfile,"a") as f:
                    f.write(stdout)
                    f.write("\n\n")

            if stderr!="":
                print(stderr)
                with open(outfile,"a") as f:
                    f.write(stderr)
                    f.write("\n\n")"""

            if stdout != "":
                print(stdout)
            if stdout != "":
                print(stderr)
            with open(outfile,"a") as f:
                if stdin != "":
                    f.write(prompt)
                    f.write(stdin+"\n")
                if stdout != "":
                    f.write(stdout+"\n")
                if stderr != "":
                    f.write(stderr+"\n")
        except Empty:
            pass



def get_timestamp():
    now = datetime.datetime.now()
    # YYYY-MM-DD-HHMMSS
    return now.strftime("%Y-%m-%d_%I.%M.%S%p")

  
if __name__ == "__main__":

    current_time = get_timestamp()
    output_filename = f"termlogger_session_{current_time}.txt"
    try:
        output_path = get_next_slice(sys.argv,"-o")
    except:
        try:
            output_path = get_next_slice(sys.argv,"--output")
        except:
            output_path = os.getcwd()

    out_file = os.path.join(output_path,output_filename)
    does_exist = os.path.exists(out_file)
    with open(out_file,"a" if does_exist else "w") as f:
        f.write(f"[[ TERMLOGGER OUTPUT. STARTED @ {current_time} ]]\n\n")

    main(out_file)
