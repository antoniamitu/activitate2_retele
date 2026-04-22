# client.py
import socket

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 9999
BUFFER_SIZE = 1024
TIMEOUT = 5
ENCODING = 'utf-8'

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.settimeout(TIMEOUT)

este_conectat = False


def trimite_comanda(mesaj: str) -> str:
    try:
        client_socket.sendto(mesaj.encode(ENCODING), (SERVER_HOST, SERVER_PORT))
        date_brute, _ = client_socket.recvfrom(BUFFER_SIZE)
        return date_brute.decode(ENCODING)
    except socket.timeout:
        return "EROARE: Serverul nu raspunde (timeout)."
    except Exception as e:
        return f"EROARE: {e}"


def deconectare_politicoasa():
    global este_conectat

    if not este_conectat:
        return

    raspuns = trimite_comanda("DISCONNECT")
    print(raspuns)

    if raspuns.startswith("OK"):
        este_conectat = False


print("=" * 55)
print("  CLIENT UDP - Seminar 9")
print("=" * 55)
print("  Comenzi disponibile:")
print("    CONNECT              - conectare la server")
print("    DISCONNECT           - deconectare de la server")
print("    PUBLISH <mesaj>      - publicare mesaj")
print("    DELETE <id>          - stergere mesaj dupa ID")
print("    LIST                 - afisare toate mesajele")
print("    EXIT                 - inchidere client")
print("=" * 55)
print()

while True:
    try:
        intrare = input(">> ").strip()
    except (KeyboardInterrupt, EOFError):
        deconectare_politicoasa()
        print("\nInchidere client...")
        break

    if not intrare:
        continue

    parti = intrare.split(' ', 1)
    comanda = parti[0].upper()
    argumente = parti[1] if len(parti) > 1 else ''

    if comanda == 'EXIT':
        deconectare_politicoasa()
        print("Inchidere client...")
        break

    elif comanda == 'CONNECT':
        raspuns = trimite_comanda(intrare)
        print(raspuns)

        if raspuns.startswith("OK"):
            este_conectat = True

    elif comanda == 'DISCONNECT':
        raspuns = trimite_comanda(intrare)
        print(raspuns)

        if raspuns.startswith("OK"):
            este_conectat = False

    elif comanda == 'PUBLISH':
        if not este_conectat:
            print("EROARE LOCALA: Trebuie sa te conectezi mai intai.")
            continue

        mesaj = argumente.strip()
        if not mesaj:
            print("EROARE LOCALA: Trebuie sa furnizezi un mesaj pentru PUBLISH.")
            continue

        raspuns = trimite_comanda(f"PUBLISH {mesaj}")
        print(raspuns)

    elif comanda == 'DELETE':
        if not este_conectat:
            print("EROARE LOCALA: Trebuie sa te conectezi mai intai.")
            continue

        id_text = argumente.strip()
        if not id_text:
            print("EROARE LOCALA: Trebuie sa furnizezi ID-ul mesajului.")
            continue

        if not id_text.isdigit():
            print("EROARE LOCALA: ID-ul trebuie sa fie un numar intreg pozitiv.")
            continue

        raspuns = trimite_comanda(f"DELETE {id_text}")
        print(raspuns)

    elif comanda == 'LIST':
        if not este_conectat:
            print("EROARE LOCALA: Trebuie sa te conectezi mai intai.")
            continue

        if argumente.strip():
            print("EROARE LOCALA: Comanda LIST nu primeste argumente.")
            continue

        raspuns = trimite_comanda("LIST")
        print(raspuns)

    else:
        print(f"Comanda '{comanda}' nu este recunoscuta de client.")
        print("Comenzi valide: CONNECT, DISCONNECT, PUBLISH, DELETE, LIST, EXIT")

client_socket.close()
print("Socket inchis. La revedere!")