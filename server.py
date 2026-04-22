# server.py
import socket

HOST = '127.0.0.1'
PORT = 9999
BUFFER_SIZE = 1024
ENCODING = 'utf-8'

clienti_conectati = {}
mesaje = {}
urmatorul_id = 1

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))


def este_client_conectat(adresa_client):
    return adresa_client in clienti_conectati


def construieste_raspuns_lista():
    if not mesaje:
        return "OK: Nu exista mesaje publicate."

    linii = ["OK: Lista mesajelor publicate:"]
    for mesaj_id in sorted(mesaje.keys()):
        text = mesaje[mesaj_id]['text']
        linii.append(f"[{mesaj_id}] {text}")

    raspuns = "\n".join(linii)

    if len(raspuns.encode(ENCODING)) > BUFFER_SIZE:
        return (
            "EROARE: Lista mesajelor este prea mare pentru un singur raspuns UDP. "
            "Sterge unele mesaje sau publica mesaje mai scurte."
        )

    return raspuns


def trimite_raspuns(raspuns, adresa_client):
    server_socket.sendto(raspuns.encode(ENCODING), adresa_client)
    print(f"[TRIMIS]  Catre {adresa_client}: '{raspuns}'")


print("=" * 50)
print(f"  SERVER UDP pornit pe {HOST}:{PORT}")
print("  Asteptam mesaje de la clienti...")
print("=" * 50)

while True:
    try:
        date_brute, adresa_client = server_socket.recvfrom(BUFFER_SIZE)
        mesaj_primit = date_brute.decode(ENCODING).strip()

        if not mesaj_primit:
            raspuns = "EROARE: Mesaj gol."
            trimite_raspuns(raspuns, adresa_client)
            continue

        parti = mesaj_primit.split(' ', 1)
        comanda = parti[0].upper()
        argumente = parti[1] if len(parti) > 1 else ''

        print(f"\n[PRIMIT] De la {adresa_client}: '{mesaj_primit}'")

        if comanda == 'CONNECT':
            if este_client_conectat(adresa_client):
                raspuns = "EROARE: Esti deja conectat la server."
            else:
                clienti_conectati[adresa_client] = True
                nr_clienti = len(clienti_conectati)
                raspuns = f"OK: Conectat cu succes. Clienti activi: {nr_clienti}"
                print(f"[SERVER] Client nou conectat: {adresa_client}")

        elif comanda == 'DISCONNECT':
            if este_client_conectat(adresa_client):
                del clienti_conectati[adresa_client]
                raspuns = "OK: Deconectat cu succes. La revedere!"
                print(f"[SERVER] Client deconectat: {adresa_client}")
            else:
                raspuns = "EROARE: Nu esti conectat la server."

        elif comanda == 'PUBLISH':
            if not este_client_conectat(adresa_client):
                raspuns = "EROARE: Nu esti conectat la server."
            else:
                text_mesaj = argumente.strip()

                if not text_mesaj:
                    raspuns = "EROARE: Mesajul pentru PUBLISH nu poate fi gol."
                else:
                    mesaj_id = urmatorul_id
                    urmatorul_id += 1

                    mesaje[mesaj_id] = {
                        'autor': adresa_client,
                        'text': text_mesaj
                    }

                    raspuns = f"OK: Mesaj publicat cu ID={mesaj_id}"
                    print(f"[SERVER] Mesaj publicat: ID={mesaj_id}, autor={adresa_client}")

        elif comanda == 'DELETE':
            if not este_client_conectat(adresa_client):
                raspuns = "EROARE: Nu esti conectat la server."
            else:
                id_text = argumente.strip()

                if not id_text:
                    raspuns = "EROARE: Trebuie sa specifici ID-ul mesajului."
                else:
                    try:
                        mesaj_id = int(id_text)

                        if mesaj_id <= 0:
                            raspuns = "EROARE: ID invalid."
                        elif mesaj_id not in mesaje:
                            raspuns = "EROARE: Nu exista mesaj cu acest ID."
                        elif mesaje[mesaj_id]['autor'] != adresa_client:
                            raspuns = "EROARE: Nu poti sterge mesajul altui client."
                        else:
                            del mesaje[mesaj_id]
                            raspuns = f"OK: Mesajul cu ID={mesaj_id} a fost sters."
                            print(f"[SERVER] Mesaj sters: ID={mesaj_id}, autor={adresa_client}")

                    except ValueError:
                        raspuns = "EROARE: ID-ul trebuie sa fie un numar intreg."

        elif comanda == 'LIST':
            if not este_client_conectat(adresa_client):
                raspuns = "EROARE: Nu esti conectat la server."
            else:
                raspuns = construieste_raspuns_lista()

        else:
            raspuns = (
                f"EROARE: Comanda '{comanda}' este necunoscuta. "
                "Comenzi valide: CONNECT, DISCONNECT, PUBLISH, DELETE, LIST"
            )

        trimite_raspuns(raspuns, adresa_client)

    except KeyboardInterrupt:
        print("\n[SERVER] Oprire server...")
        break
    except Exception as e:
        print(f"[EROARE] {e}")

server_socket.close()
print("[SERVER] Socket inchis.")