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

## Notes
- The host must be waiting before the guest joins
- Next time, the host only runs `python3 chat.py host` (the address stays the same)
- On the same network, the host also starts with `python3 chat.py host`
- macOS and Windows are not tested yet

## Troubleshooting
- `hostname: No such file`: wait a few seconds and run the `cat` command again
- `Operation not permitted` with torsocks: use the `.onion` address, not `127.0.0.1`
- Tor connection fails: check that the host is still waiting, then retry
