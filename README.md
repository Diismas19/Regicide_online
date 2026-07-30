# Regicide Online (Terminal Edition)

A cooperative online multiplayer card game, based on the official rules of the board game **Regicide**. 

Currently, the game is fully functional through the terminal (CMD/Command Prompt), but a complete Graphical User Interface (GUI) using `pygame` (featuring card and board graphics) is in development and coming soon!

## Game Rules
To understand how to play, the combos, and the suit powers, please read the official rules. 
You can download the original rulebook and support the creators by visiting the official Regicide website:
[How to Play Regicide](https://www.regicidegame.com/how-to-play/)

## Installation and Requirements

To play, all players must have **Python** installed on their computers.

**For Windows Users:**
You can easily download and install Python in two ways:
1. **Via Microsoft Store:** Open the Windows Store, search for "Python", and install the latest version. This is the easiest method!
2. **Via Official Website:** Go to [python.org/downloads](https://www.python.org/downloads/), download the installer, and **remember to check the box "Add Python to PATH"** during installation.

**Downloading the game:**
Click the green `<> Code` button here on GitHub and select "Download ZIP". Extract the folder to your computer.

---

## How to Play Online with Friends

Since this game does not have a dedicated global server, one player will need to act as the **Host** (running the server instance), and the others will connect to them. To play remotely, we recommend using free Virtual Private Networks (VPNs) such as **Radmin VPN** or **Hamachi**.

### Step 1: Setting up the Network (VPN)
1. All players must download and install [Radmin VPN](https://www.radmin-vpn.com/) or [Hamachi](https://vpn.net/).
2. The **Host** opens the software, clicks "Create Network", and sets a network name and password.
3. The **Other Players** click "Join Network" and enter the name and password created by the Host.
4. You are now connected to the same virtual network! Write down the **Host's IP address** shown in the app (e.g., `26.14.58.120`).

### Step 2: Starting the Server (Host Only)
1. The Host opens a terminal (CMD) inside the game folder.
2. Run the command:
   `python server.py`
3. The server will start and listen for connections. **Do not close this window.**

### Step 3: Joining the Game (All Players)
1. Each player (including the Host) must open a *new* terminal (CMD) inside the game folder.
2. Run the command:
   `python client.py`
3. **If you are the Host:** When the game asks for the IP, leave it blank and just press ENTER (it will automatically connect to localhost).
4. **If you are a Guest:** When the game asks for the IP, type the Host's IP you got from Radmin VPN/Hamachi.
5. Enter your names. The Host then types `start` to deal the cards and begin the match!

## Terminal Game Commands
When it is your turn, the game will notify you of the current phase. You will use numbers to select cards from your hand:
* **To play cards:** Type the card indexes. Ex: `0 2` (plays the first and third card in your hand).
* **To discard (take damage):** Type the indexes of the cards you want to sacrifice. Ex: `1`.
* **To yield:** Type `yield`.