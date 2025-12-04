from tkinter import *
from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk
from PIL import ImageTk,Image
import time

import airsim_user

import serial
import threading
import json

ozadje = "#404faf"
zelena = "#3d9800"
rdeca = "#ba0008"
siva = "#393939"


root = Tk();
root.title("Aplikacija");
root.geometry("800x600");
root.minsize(520, 600)
#root.state('zoomed')
root.configure(bg=ozadje)
#root.iconbitmap("LK.ico")
#root.attributes('-alpha',0.9)

running = False

tabcontrol = ttk.Notebook(root)
tabcontrol.pack(expand = 1, fill ="both")


tab1 = Frame(tabcontrol, bg=ozadje)
tab2 = Frame(tabcontrol, bg=ozadje)
tab3 = Frame(tabcontrol, bg=ozadje)

tabcontrol.add(tab1, text="Serijska komunikacija")
tabcontrol.add(tab2, text="AirSim simulator")
tabcontrol.add(tab3, text="Kamera")

ser = None



def on_closing():
	try:
		ser.close()
	except:
		pass

	root.destroy()


#def funkcija():
#	ime_dat = filedialog.askopenfilename()
#	if ime_dat != "":
#		messagebox.showinfo("Opozorilo", "Odprli ste " + ime_dat)



def btn_serial_conn_click():
	if btn_serial_conn["text"] == "ZAPRI PORT":
		if zapriPort() == TRUE:
			btn_serial_conn.config(text="ODPRI PORT", bg=zelena)
			lbl.configure(text="COM PORT (če prazno avtomatsko najde prvega odprtega, za specifični port napiši številko):", bg=rdeca)
	else:
		if odpriPort() == TRUE:
			btn_serial_conn.config(text="ZAPRI PORT", bg=rdeca)
			lbl.configure(text="Odprt COM PORT: " + ser.port, bg=zelena)


def odpriPort():
	global ser
	if port_num_entry.get() == "": # avtomatsko najde port (alternativa je port="...")
		for i in range(1, 257):
			try:
				ser = serial.Serial("COM" +  str(i))
				threading.Thread(target=beri).start()
				return TRUE
				break
			except:
				pass

		messagebox.showinfo("Opozorilo", "Noben COM PORT ni na voljo.")
		return FALSE
	else: # odpre vnešeni port
		try:
			ser = serial.Serial("COM" +  port_num_entry.get())	
			threading.Thread(target=beri).start()
			return TRUE
		except Exception as napaka:
			messagebox.showinfo("Opozorilo", str(napaka))
			return FALSE


def zapriPort():
	global ser
	ser.close()
	#try:
	#	ser.close()
	#except:
	#	pass


def poslji():
	if btn_serial_conn["text"] == "ZAPRI PORT":
		ser.write(bytes(input.get() + "\n", "ascii"))
	else:
		messagebox.showinfo("Opozorilo", "Ni povezave.")
		
def beri(): # pridobivanje podatkov iz ploščice
	st_vrstic = 0

	running = True
	global ser
	while 1:
		line = ""
		while 1:
			c = ser.read()
			try:
				if ord(c) == 10: # new line
					break
			except:
				zapriPort()
				btn_serial_conn.config(text="ODPRI PORT", bg=zelena)
				lbl.configure(text="COM PORT (če prazno avtomatsko najde prvega odprtega, za specifični port napiši številko):", bg=rdeca)
				#time.sleep(3)
				#if odpriPort() == TRUE:
				#	btn_serial_conn.config(text="ZAPRI PORT", bg=rdeca)
				#	lbl.configure(text="Odprt COM PORT: " + ser.port, bg=zelena)
				#else:
				#	messagebox.showinfo("Opozorilo", "Poskusil sem se znova povezati po 3 sekundah, vendar neuspesno.")
				return

			line += chr(ord(c))

			#if line == "0":
			#	lbl_curr_driver.configure(text="ROČNO UPRAVLJANJE", bg=zelena)
			#elif line == "1":
			#	lbl_curr_driver.configure(text="AVTONOMNA VOŽNJA", bg=rdeca)
			#else: # neustrezen ukaz
			#	pass

		senzor = json.loads(line)
		try:
			#print(senzor["SENZOR"] + " " + str(senzor["X"]) + " " + str(senzor["Y"]) + " " + str(senzor["Z"]) + "\n")
			if "Pospeskometer" in senzor["SENZOR"] and lbl_curr_driver["text"] == "AVTONOMNA VOŽNJA":
				airsim_user.Ploscica(senzor, text1_tab2, var)

				#print("nasel pospeskometer: ", POSPESKOMETER)

			#if lbl_curr_driver["text"] == "ROČNO UPRAVLJANJE":
			#	airsim_user.Ploscica(POSPESKOMETER)

				#print("test ", POSPESKOMETER["X"])
		except Exception as napaka:
			pass
			#print(str(napaka))
		
		if len(line) == 2:
			if lbl_curr_driver["text"] == "ROČNO UPRAVLJANJE":
				lbl_curr_driver.configure(text="AVTONOMNA VOŽNJA", bg=rdeca)
			else:
				lbl_curr_driver.configure(text="ROČNO UPRAVLJANJE", bg=zelena)

			#print("inside " + line + " dolzina " + str(len(line)))
			#if "0" in line:
			#	lbl_curr_driver.configure(text="ROČNO UPRAVLJANJE", bg=zelena)
			#elif "1" in line:
			#	lbl_curr_driver.configure(text="AVTONOMNA VOŽNJA", bg=rdeca)
			#else: # neustrezen ukaz
			#	pass
		
		if len(line) == 2:
			text.insert(END, lbl_curr_driver["text"] + '\n')
		else:
			text.insert(END, line + '\n')

		st_vrstic += 1

		if (st_vrstic == 50):
			text.delete(1.0,END)

			st_vrstic = 0
		text.see(END)

	
def air_sim_komunikacija():
	if btn_airsim_conn["text"] == "VZPOSTAVI POVEZAVO Z AIRSIM SIMULATORJEM":
		airsim_user.poveziAirSim(btn_airsim_conn, my_label, text1_tab2, lbl_curr_driver, var, R1, R2)
	else:
		airsim_user.prekiniAirSim(btn_airsim_conn)




lbl = Label(tab1, text="COM PORT (če prazno avtomatsko najde prvega odprtega, za specifični port napiši številko):", bg=rdeca, fg="white")
lbl.pack(pady=5);
lbl.configure(font=("Calibri", 10, "bold"))


port_num_entry = Entry(tab1, width=5, justify=CENTER, bd=5, relief=FLAT)
port_num_entry.pack(pady=5)


btn_clear_log1 = Button(tab1, text="POČISTI LOG", command=lambda:text.delete(1.0,END), bg="#393939", borderwidth=5,
					activebackground="#393939", relief=FLAT, bd=0, fg="white", pady=5, activeforeground="white")
btn_clear_log1.configure(font=("Calibri", 10, "bold"))
btn_clear_log1.pack(side=BOTTOM, fill=X, pady=10, padx=10);


btn_serial_conn = Button(tab1, text="ODPRI PORT", command=btn_serial_conn_click, bg="#3d9800", borderwidth=5, relief=FLAT,
				  activebackground="#3d9800", bd=0, fg="white", pady=5, activeforeground="white")
btn_serial_conn.configure(font=("Calibri", 10, "bold"))
btn_serial_conn.pack(side=BOTTOM, fill=X, pady=10, padx=10);


#frame = Frame(tab1, bd=5, bg="#c4c8e5", height=100)
#frame.pack(fill=X, padx=10, pady=5);
#
#input = Text(frame, bd=5, relief=FLAT, height=1,)
#input.pack(padx=10, pady=5, fill=X)
#input.configure(font=("Calibri", 12 ))
#
#gumb = Button(frame, text="Pošlji", bd=0, pady=5, command=poslji).pack(pady=5)

frame = Frame(tab1, bd=5, bg="#c4c8e5", height=10)
frame.pack(fill=X, padx=10, pady=5)

input = Text(frame, bd=5, relief=FLAT, height=1)
input.grid(sticky="we")
frame.grid_columnconfigure(0, weight=1)
input.configure(font=("Calibri", 12 ))

gumb = Button(frame, text="Pošlji", bd=0, pady=5, command=poslji)
gumb.grid(row=0, column=1, padx=(5,0))



text = Text(tab1, bd=5, relief=FLAT)
text.pack(fill=BOTH, expand=TRUE, pady=5, padx=10)
text.configure(font=("Calibri", 12 ))


#------------------------------------TAB2---------------------------------#

lbl_curr_driver = Label(tab2, text="STANJE: ROČNO UPRAVLJANJE / AVTONOMNA VOŽNJA", bg=siva, fg="white")
lbl_curr_driver.pack(padx=10, pady=10, fill=X)
lbl_curr_driver.configure(font=("Calibri", 12, "bold"))


btn_airsim_conn = 3

#btn_zapri2 = Button(tab2, text="Zapri povezavo z AirSim simulatorjem", state=DISABLED, bg="#de5d83", borderwidth=5,
#				  activebackground="#3333ff", relief=FLAT, bd=0)
#btn_zapri2.config(command=lambda:prekiniAirSim(btn_open2, btn_zapri2))
#btn_zapri2.pack(side=BOTTOM, fill=X, pady=5, padx=10);

text1_tab2 = 3

my_label = 3


btn_clear_log2 = Button(tab2, text="POČISTI LOG", command=lambda:text1_tab2.delete(1.0,END), bg="#393939", borderwidth=5,
					activebackground="#393939", relief=FLAT, bd=0, fg="white", pady=5, activeforeground="white")
btn_clear_log2.configure(font=("Calibri", 10, "bold"))
btn_clear_log2.pack(side=BOTTOM, fill=X, pady=10, padx=10);

btn_airsim_conn = Button(tab2, text="VZPOSTAVI POVEZAVO Z AIRSIM SIMULATORJEM", 
				   bg=zelena, borderwidth=5, relief=FLAT, activebackground=zelena, bd=0, fg="white", pady=5, activeforeground="white")
btn_airsim_conn.config(command=lambda:threading.Thread(target=air_sim_komunikacija).start())
btn_airsim_conn.configure(font=("Calibri", 10, "bold"))
btn_airsim_conn.pack(side=BOTTOM, fill=X, pady=10, padx=10)




text1_tab2 = Text(tab2, bd=5, relief=FLAT)
text1_tab2.pack(side=LEFT, fill=BOTH, expand=TRUE,  pady=5, padx=10)
text1_tab2.configure(font=("Calibri", 12))

var = IntVar()
R1 = Radiobutton(tab2, text="tarča", variable=var, value=1,
                anchor = W)
R1.pack(padx=(0, 10), pady=(5))


R2 = Radiobutton(tab2, text="ploscica", variable=var, value=2,
                  anchor = W)
R2.pack(padx=(0, 10), pady=(5))

#R3 = Radiobutton(tab2, text="avtonomno", variable=var, value=3,
#                  anchor = W)
#R3.pack(padx=(0, 10), pady=(5))


var.set(1)

	
#my_img = ImageTk.PhotoImage(Image.open("demo_slika.png"))
#my_label = Label(tab3, image=my_img)
my_label = Label(tab3)
my_label.pack(side=TOP, pady=10, padx=10, anchor=CENTER, expand=TRUE)


tabcontrol.bind('<<NotebookTabChanged>>', lambda a:lbl_curr_driver.focus())
root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop();