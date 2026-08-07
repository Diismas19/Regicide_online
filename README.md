# Regicide Online

A cooperative online multiplayer card game, based on the official rules of the board game **Regicide**. 

This project features a custom client-server architecture and a complete Graphical User Interface (GUI) built with `pygame`, providing a fully visual experience with interactive card graphics, real-time stat tracking, and network multiplayer support!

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

**Installing Dependencies:**
Before playing, you need to install the required graphics library (`pygame`). 
Open a terminal (CMD or PowerShell) inside the extracted game folder and run:
`pip install pygame`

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
   `python gui.py`
3. The terminal will ask for the Server IP:
   * **If you are the Host:** Leave it blank and just press ENTER (it will automatically connect to localhost).
   * **If you are a Guest:** Type the Host's IP you got from Radmin VPN/Hamachi and press ENTER.
4. Enter your Player Name.
5. The graphical window will open! Once everyone is in the lobby, the Host can press **ENTER** on their keyboard to deal the cards and start the match!

## GUI Controls
The game is completely interactive and played using your mouse:
* **Selecting Cards:** Click on the cards in your hand to select them (they will "pop up" and highlight in yellow). Click again to deselect.
* **Playing Cards:** Select the card(s) you want to play and click the green **PLAY** button.
* **Yielding:** If you cannot or do not want to play a card during your turn, click the gray **YIELD** button.
* **Taking Damage:** During the DISCARD phase, look at the required discard value on the screen. Select the cards you want to sacrifice to match or exceed that value, then click the red **DISCARD** button.
* **Jester (Solo Mode):** If you are playing alone, you can click the purple **JESTER** button to discard your current hand and draw 8 new cards (usable twice per game).