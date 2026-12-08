# Private Terminal

A two-person, end-to-end encrypted terminal chat written in Python.
The **host** creates the chat and the **guest** joins it.
Tested on Ubuntu.

## 1. Install (both computers)

    sudo apt update
    sudo apt install git python3-nacl tor torsocks
    git clone https://github.com/AlejandroTercerosPerez/private-terminal
    cd private-terminal

## 2. Host (first computer, needs sudo)

Set up the Tor address (only once):

    printf 'HiddenServiceDir /var/lib/tor/chat/\nHiddenServicePort 5050 127.0.0.1:5050\n' | sudo tee -a /etc/tor/torrc
    sudo systemctl restart tor

Wait a few seconds, get your address and send it privately to your guest:

    sudo cat /var/lib/tor/chat/hostname

Start the chat:

    python3 chat.py host

## 3. Guest (second computer)

No Tor setup needed:

    torsocks python3 chat.py join HOST_ADDRESS.onion

## 4. Chat
- Compare the safety code by phone, then both type `yes`
- Type `/quit` to leave

## Same network (without Tor)

    python3 chat.py join HOST_IP

## Security
Learning project, not audited, no replay protection yet.
