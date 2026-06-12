import sys
import subprocess

def shenronprepareenvironment():
    requiredpackages = ["requests", "pysocks"]
    installedany = False
    
    for package in requiredpackages:
        try:
            __import__(package)
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"])
            installedany = True
            
    import os
    os.system('cls' if os.name == 'nt' else 'clear')

shenronprepareenvironment()

import os
import time
import threading
import requests
import re
from tkinter import filedialog, Tk

DISCORD_LINK = "https://discord.gg/shhkdRvA"

validproxieslist = []
printlock = threading.Lock()

def gokuclearscreen():
    os.system('cls' if os.name == 'nt' else 'clear')

def vegetadisplaymenu():
    gokuclearscreen()
    print("           ULTIMATE PROXY TOOL v2.0               ")
    print("")
    print(f" Support: {DISCORD_LINK}")
    print("")
    print("Menu:")
    print(" 1. Select Proxy File & Run Lookup/Checker")
    print(" 2. Sort Valid Proxies by Ms")
    print(" 3. Exit")
    print("==================================================")

def bulmaopenfilepicker():
    root = Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    print("[*] Opening File Explorer... Please select your proxy text file.")
    filepath = filedialog.askopenfilename(
        title="Select Proxy Text File",
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )
    root.destroy()
    return filepath

def beerusparseproxy(rawline):
    line = rawline.strip()
    if not line:
        return None
        
    protocol = "http"
    protonatch = re.match(r'^(http|https|socks4|socks5)://', line, flags=re.IGNORECASE)
    if protonatch:
        protocol = protonatch.group(1).lower()
        line = re.sub(r'^(http|https|socks4|socks5)://', '', line, flags=re.IGNORECASE)
    
    if '@' in line:
        parts = line.split('@')
        if len(parts) == 2:
            auth, netloc = parts[0], parts[1]
            netlocparts = netloc.split(':')
            authparts = auth.split(':')
            if len(netlocparts) == 2 and len(authparts) == 2:
                return {
                    "protocol": protocol,
                    "ip": netlocparts[0], "port": netlocparts[1],
                    "user": authparts[0], "pass": authparts[1],
                    "cleanformat": f"{auth}@{netloc}"
                }

    parts = line.split(':')
    
    if len(parts) == 2:
        return {
            "protocol": protocol,
            "ip": parts[0], "port": parts[1],
            "user": None, "pass": None,
            "cleanformat": f"{parts[0]}:{parts[1]}"
        }
        
    elif len(parts) == 4:
        return {
            "protocol": protocol,
            "ip": parts[0], "port": parts[1],
            "user": parts[2], "pass": parts[3],
            "cleanformat": f"{parts[0]}:{parts[1]}:{parts[2]}:{parts[3]}"
        }
        
    return None

def piccolotestsingleproxy(proxyobj):
    cleanstr = proxyobj["cleanformat"]
    proto = proxyobj["protocol"]
    
    if proto == "https":
        proto = "http"
        
    if proxyobj["user"] and proxyobj["pass"]:
        proxyurl = f"{proto}://{proxyobj['user']}:{proxyobj['pass']}@{proxyobj['ip']}:{proxyobj['port']}"
    else:
        proxyurl = f"{proto}://{proxyobj['ip']}:{proxyobj['port']}"
        
    proxiesdict = {
        "http": proxyurl,
        "https": proxyurl
    }
    
    testurl = "http://ip-api.com/json/?fields=status,country,proxy,hosting"
    starttime = time.time()
    
    try:
        response = requests.get(testurl, proxies=proxiesdict, timeout=6)
        latency = int((time.time() - starttime) * 1000)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                country = data.get("country", "Unknown")
                ishosting = data.get("hosting", False)
                proxytype = f"{proxyobj['protocol'].upper()} (Datacenter/Elite)" if ishosting else f"{proxyobj['protocol'].upper()} (Residential/Private)"
                
                with printlock:
                    print(f"[VALID] {cleanstr} | Country: {country} | Latency: {latency}ms | Type: {proxytype}")
                
                proxyinfo = {
                    "proxy": cleanstr,
                    "country": country,
                    "latency": latency,
                    "type": proxytype
                }
                validproxieslist.append(proxyinfo)
                
                with open("valid_proxies.txt", "a") as f:
                    f.write(f"{cleanstr}\n")
                    
    except Exception:
        pass

def trunksrunchecker():
    gokuclearscreen()
    print("--- [ Option 1: Proxy Lookup & Checker ] ---\n")
    
    filepath = bulmaopenfilepicker()
    if not filepath or not os.path.exists(filepath):
        print("[!] No file selected or file does not exist.")
        input("\nPress Enter to return to menu...")
        return

    print(f"[*] Reading from: {os.path.basename(filepath)}")
    
    parsedproxies = []
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parsed = beerusparseproxy(line)
            if parsed:
                parsedproxies.append(parsed)

    if not parsedproxies:
        print("[!] No valid proxy formats detected in the file.")
        print("Supported formats: IP:PORT, IP:PORT:USER:PASS, USER:PASS@IP:PORT")
        input("\nPress Enter to return to menu...")
        return

    print(f"[*] Successfully parsed {len(parsedproxies)} proxies.\n")
    
    validproxieslist.clear()
    with open("valid_proxies.txt", "w") as f:
        pass

    threads = []
    for pobj in parsedproxies:
        t = threading.Thread(target=piccolotestsingleproxy, args=(pobj,))
        threads.append(t)
        t.start()
        time.sleep(0.04)

    for t in threads:
        t.join()

    print("\n[+] Verification completed!")
    print(f"[+] Found {len(validproxieslist)} functional proxies.")
    print("[+] Results stored directly in 'valid_proxies.txt'")
    input("\nPress Enter to return to menu...")

def krillinsortproxies():
    gokuclearscreen()
    print("--- [ Option 2: Proxy Latency Sorter ] ---\n")
    
    if not validproxieslist:
        print("[!] No live checked proxies loaded in memory.")
        print("[!] Please run the Checker (Option 1) first to gather live data.")
        input("\nPress Enter to return to menu...")
        return

    try:
        maxms = int(input("Enter maximum acceptable latency (in ms): "))
    except ValueError:
        print("[!] Invalid number entered.")
        input("\nPress Enter to return to menu...")
        return

    filteredproxies = [p for p in validproxieslist if p["latency"] <= maxms]
    filteredproxies.sort(key=lambda x: x["latency"])

    if not filteredproxies:
        print(f"[-] No proxies found with a latency under {maxms}ms.")
        input("\nPress Enter to return to menu...")
        return

    filename = f"sorted_{maxms}ms.txt"
    with open(filename, "w") as f:
        for p in filteredproxies:
            f.write(f"{p['proxy']}\n")

    print(f"\n[+] Success! Saved {len(filteredproxies)} optimized proxies into '{filename}'")
    input("\nPress Enter to return to menu...")

def cellmainloop():
    while True:
        vegetadisplaymenu()
        choice = input("\nSelect an option (1-3): ").strip()
        
        if choice == "1":
            trunksrunchecker()
        elif choice == "2":
            krillinsortproxies()
        elif choice == "3":
            print(f"\nThanks for using the tool! Join our Discord: {DISCORD_LINK}")
            time.sleep(1.5)
            break
        else:
            print("[!] Invalid selection. Try again.")
            time.sleep(1)

if __name__ == "__main__":
    cellmainloop()