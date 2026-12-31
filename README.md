# Networking notes / Tarmoq bo'yicha qaydlar

Abdukarim Qarshiyev

**EN** Follow a page request from a Linux process to a backend service. Each lesson pairs an English explanation with its Uzbek counterpart. Both use the same packets, commands and diagrams.

**UZ** Sahifa so'rovini Linux jarayonidan backend xizmatigacha kuzatamiz. Har bir mavzuda inglizcha va o'zbekcha izoh bir xil paket, buyruq va chizmalar orqali tushuntiriladi.

## Learning roadmap / O'qish rejasi

- [ ] Locate the two ends of a connection / Ulanishning ikki uchini aniqlang (1-2).
- [ ] Trace how bytes reach the browser / Baytlarning brauzergacha yetib borishini kuzating (3-7).
- [ ] Read an API response and follow a redirect / API javobini o'qing va redirect yo'lini kuzating (8-9).
- [ ] Compare transports and trace a backend request / Transportlarni solishtiring va backend so'rovini kuzating (10-12).
- [ ] Trace the request, build the server, run service-to-service calls and measure the result / So'rovni kuzating, serverni quring, xizmatlarni ulang va natijani o'lchang (13-16).

## Practice roadmap / Mashqlar

- [ ] Run the local HTTP exercise in section 6. Identify the status line, headers and first byte of the body. / 6-bo'limdagi lokal HTTP mashqini bajaring. Status qatori, sarlavhalar va javob tanasining birinchi baytini toping.
- [ ] In the TCP diagram, predict the ACK for five data bytes instead of three. / TCP chizmasida uch bayt o'rniga besh bayt uzatilsa, ACK qiymatini hisoblang.
- [ ] Compare two DNS answers and their remaining TTL in section 5. / 5-bo'limda ikkita DNS javobi va ularning qolgan TTL qiymatini solishtiring.

## Contents / Mundarija

1. [Linux, terminals and sockets / Linux, terminal va soketlar](#linux)
2. [Network models and addressing / Tarmoq modellari va manzillash](#models)
3. [TCP and reliable delivery / TCP va ishonchli uzatish](#tcp)
4. [UDP datagrams / UDP datagrammalari](#udp)
5. [DNS and caching / DNS va kesh](#dns)
6. [HTTP requests and responses / HTTP so'rovlari va javoblari](#http)
7. [TLS and HTTPS / TLS va HTTPS](#tls)
8. [REST APIs / REST API](#rest)
9. [Building a simple browser / Oddiy brauzer yaratish](#browser)
10. [QUIC and HTTP/3 / QUIC va HTTP/3](#quic)
11. [Network security / Tarmoq xavfsizligi](#security)
12. [Backend infrastructure / Backend infratuzilmasi](#backend)
13. [From the user to the server / Foydalanuvchidan servergacha](#journey)
14. [Build a server and proxy / Server va proxy qurish](#build)
15. [Real-time systems / Real vaqt tizimlari](#realtime)
16. [Benchmark with wrk / wrk bilan yuklamani o'lchash](#wrk)

<a id="linux"></a>

## 1. Linux, terminals and sockets / Linux, terminal va soketlar

**EN** A process refers to open files, pipes and sockets by small integers called file descriptors. In a typical shell, 0 is standard input, 1 is output and 2 is error output. A pipe connects one process's output to another's input. A TCP server keeps a listening socket open. Each successful `accept()` returns a separate descriptor for one connection. A descriptor leak can prevent new connections even when the machine still has memory.

**UZ** Jarayon ochiq fayl, quvur va soketlarga fayl deskriptori deb ataladigan butun son orqali murojaat qiladi. Odatda 0 standart kirish, 1 standart chiqish, 2 esa xatolar oqimi. Quvur bir jarayon chiqishini boshqasining kirishiga ulaydi. TCP server tinglovchi soketni ochiq tutadi. Har bir muvaffaqiyatli `accept()` bitta ulanish uchun alohida deskriptor qaytaradi. Deskriptorlar yopilmay qolsa, xotira yetarli bo'lsa ham yangi ulanish ochilmay qolishi mumkin.

| Command / Buyruq | What to look for / Nimaga qarash kerak |
|---|---|
| `pwd`, `ls -l`, `cd` | Working directory, file permissions and navigation / Joriy katalog, fayl ruxsatlari va kataloglar bo'ylab yurish |
| `less app.log`, `rg 'timeout' app.log` | Read a log and locate matching lines / Jurnalni o'qish va mos satrlarni topish |
| `ss -ltn` | Listening TCP sockets with numeric ports / Tinglovchi TCP soketlar va port raqamlari |
| `ls /proc/$$/fd`, `ulimit -n` | Shell descriptors and the current soft limit / Shell deskriptorlari va amaldagi yumshoq chegara |
| `ps -p $$`, `tmux ls` | Current shell process and saved terminal sessions / Shell jarayoni va davom etayotgan terminal seanslari |

<a id="models"></a>

## 2. Network models and addressing / Tarmoq modellari va manzillash

![Client-server and peer-to-peer topologies / Client-server va P2P topologiyalari](images/diagrams/client-server-peers.png)

**EN** In the left picture each device receives data from the server. On the right, peers can forward parts they already hold. A peer may therefore act as both client and server. A hybrid design can use a central directory to find peers while leaving data transfer to the peers.

**UZ** Chapdagi rasmda har bir qurilma ma'lumotni serverdan oladi. O'ngda tugunlar o'zlarida bor qismlarni boshqalarga uzata oladi. Shu sababli bitta tugun ham mijoz, ham server vazifasini bajaradi. Aralash modelda tugunlar bir-birini markaziy katalog orqali topib, ma'lumotni bevosita almashishi mumkin.

### One packet, several addresses / Bitta paketdagi manzillar

**EN** In OSI terms, bits travel over the physical medium, a link frame reaches the next hop, an IP packet identifies the destination and a transport header identifies the port. Presentation, session and application functions sit above transport. On Ethernet, ARP resolves the next hop's IPv4 address to a MAC address. For an off-subnet destination that is normally the gateway's MAC. DHCP can lease an IP address, prefix, gateway and DNS settings. Static configuration supplies them directly.

**UZ** OSI modelida bitlar jismoniy muhitdan o'tadi, kanal kadri keyingi tugunga yetadi, IP paket manzilni, transport sarlavhasi esa portni bildiradi. Seans, taqdimot va ilova vazifalari transportdan yuqorida joylashgan. Ethernet tarmog'ida ARP keyingi tugunning IPv4 manzili uchun MAC manzilini topadi. Boshqa tarmoqqa ketayotgan paket uchun bu odatda shlyuzning MAC manzilidir. DHCP IP manzil, prefiks, shlyuz va DNS sozlamalarini vaqtincha ajratishi mumkin. Statik sozlashda ular qo'lda beriladi.

```text
Client                 NAT/PAT gateway          Server
192.168.1.8:52101  ->  203.0.113.7:61001  ->  198.51.100.4:443
```

**EN** The OS selects an ephemeral source port. TCP distinguishes connections by the two IP addresses and two ports. PAT records the translation so replies reach the same client. Port forwarding adds a configured mapping for incoming traffic, for example public port 8443 to an internal service on 443.

**UZ** Operatsion tizim vaqtinchalik manba portini tanlaydi. TCP ulanishlarni ikkita IP manzil va ikkita port orqali ajratadi. PAT javob o'sha mijozga qaytishi uchun moslikni jadvalga yozadi. Port forwarding kiruvchi trafik uchun oldindan qoida belgilaydi, masalan tashqi 8443-portdan ichki xizmatning 443-portiga.

### Choose the next hop / Keyingi tugunni tanlash

**EN** A host at `192.0.2.18/27` has 27 network bits and five host bits. Its subnet covers .0 through .31 (.0 is the network address and .31 is the IPv4 broadcast). To reach .28 it resolves the peer on the link. To reach .34 it consults the routing table and, for a default route via .1, resolves .1 instead. The IP destination remains .34. An Ethernet switch forwards frames inside a VLAN using MAC addresses. A router forwards packets between subnets using prefixes.

**UZ** `192.0.2.18/27` manzilida 27 bit tarmoq, besh bit host uchun ajratilgan. Subnet .0 dan .31 gacha (.0 tarmoq manzili, .31 IPv4 broadcast). .28 ga borishda host shu kanaldagi tugunning MAC manzilini topadi. .34 ga borishda marshrut jadvalini tekshiradi. Standart yo'l .1 orqali bo'lsa, .1 ning MAC manzilini topadi, paketning manzili esa .34 bo'lib qoladi. Ethernet switch VLAN ichida kadrni MAC bo'yicha, router esa subnetlar orasida paketni prefiks bo'yicha uzatadi.

```python
from ipaddress import ip_interface, ip_address
host = ip_interface("192.0.2.18/27")
print(host.network, host.network.broadcast_address)  # 192.0.2.0/27 192.0.2.31
print(ip_address("192.0.2.34") in host.network)     # False
```

<a id="tcp"></a>

## 3. TCP and reliable delivery / TCP va ishonchli uzatish

![TCP handshake and cumulative acknowledgement / TCP ulanishi va yig'ma tasdiq](images/diagrams/tcp-sequence.svg)

[Editable TCP diagram / TCP chizmasini tahrirlash](images/diagrams/tcp-sequence.excalidraw)

**EN** TCP presents an ordered byte stream. In the diagram, SYN consumes one sequence number. Three bytes starting at 101 occupy positions 101-103. ACK 104 means the receiver expects byte 104 next. With five bytes the ACK would be 106. Each direction has its own sequence space. FIN closes one direction cleanly while RST aborts the connection.

**UZ** TCP baytlarni tartiblangan oqim sifatida uzatadi. Chizmada SYN bitta ketma-ketlik raqamini egallaydi. 101 dan boshlangan uch bayt 101-103 o'rinlarini oladi. ACK 104 qabul qiluvchi keyingi baytni 104-raqam bilan kutayotganini anglatadi. Besh bayt uchun ACK 106 bo'lardi. Har bir yo'nalishning raqamlari alohida. FIN bir yo'nalishni tartibli yopadi, RST ulanishni uzadi.

| Concept / Tushuncha | English | O'zbekcha |
|---|---|---|
| Header and checksum / Sarlavha va nazorat yig'indisi | The header carries ports, sequence and ACK numbers, flags, receive window and checksum. The checksum detects many accidental transmission errors. | Sarlavhada portlar, ketma-ketlik va ACK raqamlari, bayroqlar, qabul oynasi va nazorat yig'indisi bor. Nazorat yig'indisi uzatishdagi ko'plab tasodifiy xatolarni aniqlaydi. |
| RTT and loss / RTT va yo'qotish | Round-trip time includes travel in both directions. ACK timing helps the sender estimate when to retransmit lost data. | RTT borib qaytish vaqtini o'lchaydi. ACK kelish vaqti jo'natuvchiga yo'qolgan ma'lumotni qachon takrorlashni hisoblashda yordam beradi. |
| MTU, MSS, PMTUD | A path with MTU 1500 allows 1460 TCP payload bytes with 20-byte IPv4 and TCP headers each. Options and tunnels can reduce the payload. Path MTU discovery finds a usable packet size along the route. | MTU 1500 bo'lsa, IPv4 va TCP sarlavhalari 20 baytdan joy olganda 1460 bayt yuk sig'adi. Qo'shimcha maydonlar va tunnellar uni kamaytirishi mumkin. PMTUD yo'lga mos paket hajmini aniqlaydi. |
| Buffers and flow control / Buferlar va oqim nazorati | The receive window limits outstanding data to what the receiver can buffer. A slow reader can advertise a zero window. | Qabul oynasi yo'ldagi ma'lumotni qabul buferi sig'imiga mos cheklaydi. Sekin o'quvchi nol oynani e'lon qilishi mumkin. |
| Congestion and slow start / Tirbandlik va sekin boshlash | The congestion window also limits outstanding data. Slow start grows it rapidly as ACKs arrive. Later growth and responses to loss depend on the congestion controller. | Tarmoqdagi tirbandlik oynasi ham yo'ldagi ma'lumotni cheklaydi. Slow start paytida ACK kelgani sari oyna tez kengayadi. Keyingi o'sish va yo'qotishga javob boshqaruv algoritmiga bog'liq. |
| Head-of-line blocking / Oqim boshida kutish | A gap delays delivery of later bytes on the same stream until the gap is filled. | Oqimdagi yetishmagan bayt tiklanguncha undan keyingi baytlar ilovaga topshirilmaydi. |
| TCP Fast Open | When both ends support it, a returning client can include data in its SYN. Applications must account for possible replay of early data. | Ikki tomon ham qo'llasa, qayta ulanuvchi mijoz SYN bilan ma'lumot yuborishi mumkin. Ilova ilk ma'lumot takror kelishi ehtimolini hisobga olishi kerak. |

### Small writes and delayed ACKs / Kichik xabarlar va kechiktirilgan ACK

**EN** Suppose a client writes a length prefix, then immediately writes a two-byte command. TCP can combine both writes into one segment or split them. While earlier bytes remain unacknowledged, Nagle's algorithm can hold a small write. The peer can also briefly delay an ACK while waiting for more data or an outgoing reply. If the peer needs the command before it can reply, the two waits can add visible latency. Try writing the complete command together. Compare latency and segment counts before choosing `TCP_NODELAY`.

**UZ** Mijoz avval uzunlik maydonini, keyin ikki baytli buyruqni yozsin. TCP bu yozuvlarni bitta segmentga birlashtirishi yoki bo'lib yuborishi mumkin. Oldingi baytlar hali tasdiqlanmagan bo'lsa, Nagle algoritmi kichik yozuvni ushlab turishi mumkin. Qabul qiluvchi ham navbatdagi ma'lumotni yoki javob bilan birga yuborish imkonini kutib, ACK'ni qisqa muddatga kechiktiradi. Javob berish uchun buyruq to'liq kelishi kerak bo'lsa, ikki kutish qo'shilib ketadi. Avval buyruqni yaxlit yozib ko'ring. `TCP_NODELAY` tanlashdan oldin kechikish va segmentlar sonini solishtiring.

### Listening backlog / Ulanishlar navbati

**EN** On Linux, established connections can wait in the listening socket's accept queue until the application accepts them. If this queue grows during a burst, compare the arrival rate with the application's accept rate. A larger backlog can absorb a short burst. Sustained growth calls for finding the bottleneck. Half-open handshakes are tracked separately.

**UZ** Linux'da ulanish o'rnatilgach, ilova uni qabul qilguncha u tinglovchi soketning accept navbatida turishi mumkin. Qisqa yuklama paytida navbat o'ssa, yangi ulanishlar kelish tezligini ilovaning ularni qabul qilish tezligi bilan solishtiring. Uzunroq navbat qisqa yuklamani sig'diradi. Navbat uzluksiz o'ssa, sekin ishlayotgan bosqichni topish kerak. Hali yakunlanmagan kelishuvlar alohida hisobga olinadi.

<a id="udp"></a>

## 4. UDP datagrams / UDP datagrammalari

**EN** UDP preserves message boundaries. Two sends produce two datagrams. Each may arrive, arrive late, be duplicated or disappear independently. The UDP header has source and destination ports, length and checksum. An application that needs retries, ordering or congestion control must arrange them. DNS commonly uses UDP for small queries. QUIC adds reliable streams over UDP.

**UZ** UDP xabar chegaralarini saqlaydi. Ikki marta yuborilgan xabar ikki datagramma bo'ladi. Har biri alohida yetib kelishi, kechikishi, takrorlanishi yoki yo'qolishi mumkin. Sarlavhada manba va manzil portlari, uzunlik va nazorat yig'indisi bor. Takrorlash, tartib yoki tirbandlikni boshqarish kerak bo'lsa, buni yuqori qatlam ta'minlaydi. DNS kichik so'rovlarda ko'pincha UDP ishlatadi. QUIC esa UDP ustida ishonchli oqimlar yaratadi.

<a id="dns"></a>

## 5. DNS and caching / DNS va kesh

![Resolver follows referrals / Resolver yo'llanmalar orqali javobni topadi](images/diagrams/dns-lookup.svg)

[Editable DNS diagram / DNS chizmasini tahrirlash](images/diagrams/dns-lookup.excalidraw)

**EN** A client asks a recursive resolver for a final answer. With an empty cache, the resolver can query a root server, follow its referral to the TLD server, then ask the domain's authoritative server. These iterative queries are made by the resolver. A cached delegation skips part of the journey. A cached answer can skip all three upstream queries.

**UZ** Mijoz rekursiv resolverdan yakuniy javob so'raydi. Kesh bo'sh bo'lsa, resolver ildiz serveriga murojaat qiladi, yo'llanma orqali TLD serverini topadi va domen uchun vakolatli serverdan yozuvni oladi. Bu iterativ so'rovlarni resolverning o'zi yuboradi. Delegatsiya keshda bo'lsa, ayrim bosqichlar qisqaradi. Javobning o'zi keshda bo'lsa, uchala tashqi so'rovga ham ehtiyoj qolmaydi.

| Record / Yozuv | English | O'zbekcha |
|---|---|---|
| A / AAAA | IPv4 / IPv6 address | IPv4 / IPv6 manzil |
| CNAME | Alias pointing to another name | Boshqa nomga yo'naltiruvchi taxallus |
| MX | Mail exchanger and preference | Pochta serveri va ustuvorligi |
| NS / SOA | Zone name servers / zone authority metadata | Zona nom serverlari / zona haqidagi boshqaruv ma'lumotlari |
| TXT / PTR | Text metadata / reverse lookup | Matnli ma'lumot / manzildan nomni topish |

```sh
dig +noall +answer example.com A
dig +noall +answer example.com A
dig +trace example.com
nslookup -type=MX example.com
```

**EN** Read a `dig` answer from left to right as name, remaining TTL in seconds, class, type and value. Different caches can return different answers during a DNS change because their earlier TTLs expire at different times. A shorter remaining TTL on the second query is consistent with a cache hit. Equal values alone do not establish a cache miss.

**UZ** `dig` javobi chapdan o'ngga nom, soniyalarda qolgan TTL, sinf, tur va qiymatni ko'rsatadi. DNS yozuvi o'zgarganda turli keshlardagi eski TTL har xil vaqtda tugaydi. Shu sababli javoblar vaqtincha farq qilishi mumkin. Ikkinchi so'rovda TTL kamayishi keshlangan javobga mos keladi. Bir xil TTL esa kesh ishlamaganini isbotlamaydi.

<a id="http"></a>

## 6. HTTP requests and responses / HTTP so'rovlari va javoblari

**EN** The client selects a method and a request target. The server returns a status, headers and, when allowed, a body. HTTP/1.1 separates the header block from the body with a blank line. A 404 tells you an HTTP server answered, so troubleshooting can start with the requested path. A connection refusal happens earlier.

**UZ** Mijoz metod va so'rov yo'lini tanlaydi. Server status, sarlavhalar va ruxsat etilgan hollarda javob tanasini qaytaradi. HTTP/1.1 da sarlavhalar bilan tana orasida bo'sh satr bo'ladi. 404 kelgan bo'lsa, HTTP server javob bergan va tekshiruvni so'ralgan yo'ldan boshlash mumkin. Ulanish rad etilishi esa bundan oldin yuz beradi.

### Read a real response / Haqiqiy javobni o'qing

**EN** Run the first block in a terminal. Run the second in another terminal on the same machine. Stop the server with Ctrl+C.

**UZ** Birinchi blokni terminalda ishga tushiring. Ikkinchisini shu kompyuterda boshqa terminalda bajaring. Serverni Ctrl+C bilan to'xtating.

```sh
demo_dir=$(mktemp -d)
printf 'salom\n' > "$demo_dir/hello.txt"
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$demo_dir"
```

```sh
curl -i http://127.0.0.1:8000/hello.txt
curl -I http://127.0.0.1:8000/hello.txt
curl -i http://127.0.0.1:8000/missing
```

**EN** The first request returns 200 and six body bytes including the newline. HEAD shows headers without transferring the body. The last request returns 404. In general, 1xx signals progress, 2xx success, 3xx redirection or cache validation, 4xx a problem with the request and 5xx a server-side failure.

**UZ** Birinchi so'rov 200 va yangi satr belgisi bilan birga olti bayt qaytaradi. HEAD tanani uzatmay, sarlavhalarni ko'rsatadi. Oxirgi so'rov 404 qaytaradi. Umuman, 1xx jarayon davom etishini, 2xx muvaffaqiyatni, 3xx yo'naltirish yoki kesh tekshiruvini, 4xx so'rov bilan bog'liq muammoni, 5xx server tomonidagi xatoni bildiradi.

| Header / Sarlavha | English | O'zbekcha |
|---|---|---|
| Host | Selects the intended host on a shared HTTP/1.1 server. | Bitta HTTP/1.1 serveridagi kerakli hostni ko'rsatadi. |
| Content-Type | Identifies the media type and sometimes a text charset. | Media turini va ayrim hollarda matn kodlashini bildiradi. |
| Content-Length | Counts bytes. For a compressed representation it counts the compressed bytes. | Hajmni baytlarda bildiradi. Siqilgan ma'lumotda siqilgandan keyingi baytlar sanaladi. |
| Transfer-Encoding | HTTP/1.1 chunked framing lets the sender stream a body of initially unknown length. A zero-size chunk ends the data. | HTTP/1.1 da chunked usuli hajmi oldindan noma'lum tanani bo'laklab uzatadi. Nol hajmli bo'lak ma'lumot tugaganini bildiradi. |
| Accept-Encoding / Content-Encoding | The client lists supported encodings. The server names the one used, such as gzip. | Mijoz qabul qila oladigan kodlashlarni sanaydi. Server tanlanganini, masalan gzip'ni, ko'rsatadi. |

### Keep-alive and stateless requests / Ulanishni qayta ishlatish va mustaqil so'rovlar

**EN** Two requests can share one HTTP/1.1 connection and save a second TCP handshake. The server must still determine the caller and permissions for each request. To observe reuse, run the local server below in the directory containing `hello.txt`, then run curl in a second terminal. Look for the connection reuse message before the second GET. This exercise uses Python 3.11 or newer.

**UZ** Ikkita HTTP/1.1 so'rovi bitta ulanishdan foydalansa, ikkinchi TCP kelishuviga vaqt sarflanmaydi. Server baribir har bir so'rov uchun mijozni va uning ruxsatlarini aniqlaydi. Buni kuzatish uchun `hello.txt` turgan katalogda quyidagi serverni, keyin boshqa terminalda curl'ni ishga tushiring. Ikkinchi GET oldidan ulanish qayta ishlatilgani haqidagi xabarni toping. Mashq uchun Python 3.11 yoki yangirog'i kerak.

```sh
python3 -m http.server --protocol HTTP/1.1 --bind 127.0.0.1 8001
```

```sh
curl --noproxy '*' -v -o /dev/null http://127.0.0.1:8001/hello.txt -o /dev/null http://127.0.0.1:8001/hello.txt
```

**EN** For a packet-level view, capture your own exercise on the loopback interface in Wireshark. Apply the display filter `tcp.port == 8001`. Find the handshake, then the two GET requests on the same TCP stream. A separate `ping` measures ICMP reachability, while curl exercises the HTTP service.

**UZ** Paketlarni ko'rish uchun Wireshark'da shu mashqning trafikini loopback interfeysida kuzating. `tcp.port == 8001` ko'rsatish filtrini qo'llang. Dastlab kelishuvni, keyin bitta TCP oqimidagi ikkita GET so'rovini toping. Alohida `ping` ICMP orqali manzilga yetib borishni, curl esa HTTP xizmatini tekshiradi.

<a id="tls"></a>

## 7. TLS and HTTPS / TLS va HTTPS

**EN** With HTTPS over TCP, TLS runs between the TCP connection and HTTP. During a typical certificate-based handshake, the server presents a certificate chain and proves possession of the matching private key. The client checks the hostname, validity period and chain against its trust store. The peers establish symmetric traffic keys to protect application data. A digital signature authenticates a signed message. Encryption protects its confidentiality. SSL is the historical predecessor of TLS.

**UZ** TCP ustidagi HTTPS'da TLS TCP ulanishi bilan HTTP orasida ishlaydi. Sertifikatga asoslangan odatiy kelishuvda server sertifikatlar zanjirini taqdim etadi va tegishli maxfiy kalitga ega ekanini isbotlaydi. Mijoz host nomini, amal qilish muddatini va zanjirni ishonchli sertifikat markazlari ro'yxati orqali tekshiradi. Tomonlar trafikni himoyalaydigan simmetrik kalitlarni hosil qiladi. Raqamli imzo imzolangan xabarning haqiqiyligini, shifrlash esa maxfiyligini ta'minlaydi. SSL TLS'dan oldin ishlatilgan protokoldir.

```sh
openssl s_client -connect example.com:443 -servername example.com -verify_hostname example.com -verify_return_error </dev/null
```

**EN** SNI selects the hostname during negotiation. Read the negotiated protocol and verification result before interpreting any HTTP error.

**UZ** SNI kelishuv vaqtida host nomini bildiradi. HTTP xatosini tahlil qilishdan oldin kelishilgan protokol va sertifikatni tekshirish natijasiga qarang.

<a id="rest"></a>

## 8. REST APIs / REST API

**EN** Model resources with stable names such as `/books/27`. Each request carries the information needed to process it. GET reads a representation. POST to `/books` can create a book, returning 201 and its Location. PUT replaces the state at a known URL, PATCH describes an update, and DELETE removes the resource.

**UZ** Resursga `/books/27` kabi barqaror nom bering. Har bir so'rov uni qayta ishlash uchun kerakli ma'lumotni olib yuradi. GET resurs tasvirini o'qiydi. `/books` ga POST yangi kitob yaratib, 201 va Location sarlavhasini qaytarishi mumkin. PUT ma'lum URL'dagi holatni almashtiradi, PATCH o'zgarishni ifodalaydi, DELETE resursni o'chiradi.

**EN** Idempotency concerns the intended effect of repeating a request. Two identical PUTs can leave a book in the same state. Repeating a creation POST after a timeout may create a second book unless the API deduplicates it. For long lists, offset pagination is easy to navigate but inserts can shift page boundaries. A cursor based on a stable order and unique tie-breaker can resume after the last item. Compression reduces large JSON responses at the cost of CPU.

**UZ** Idempotentlik bir xil so'rovni takrorlashning ko'zlangan ta'siriga tegishli. Ikkita bir xil PUT kitobni bir xil holatda qoldirishi mumkin. Javobni kutish muddati tugagach yaratish POST so'rovi takrorlansa, API takrorlarni ajratmasa, ikkinchi kitob yaratilishi mumkin. Uzun ro'yxatda offset orqali sahifalash oson, ammo yangi yozuvlar sahifa chegarasini siljitadi. Barqaror tartib va teng qiymatlarni ajratuvchi noyob kalitga tayangan kursor oxirgi yozuvdan davom ettiradi. Siqish katta JSON javoblarini kichraytiradi, lekin protsessor vaqtini sarflaydi.

### Benchmarking pagination / Sahifalash unumdorligini o'lchash

**EN** To choose between 20 and 100 rows per page, fetch the same 100 rows under both settings. Keep the dataset, concurrency, connection reuse and cache state comparable. Record requests made, bytes transferred, time to first page and time to the final row. Over repeated runs report p95 latency together with failures. A fast first page can still mean a slow full export.

**UZ** Bir sahifaga 20 yoki 100 qator berishni tanlash uchun ikkala holatda ham bir xil 100 qatorni oling. Ma'lumotlar, parallel so'rovlar soni, ulanishdan qayta foydalanish va kesh holatini bir xil tuting. So'rovlar soni, uzatilgan baytlar, birinchi sahifa va oxirgi qatorgacha o'tgan vaqtni yozing. Takroriy o'lchovlarda p95 kechikish bilan birga xatolarni ham ko'rsating. Birinchi sahifa tez kelgani bilan butun ro'yxat sekin yuklanishi mumkin.

<a id="browser"></a>

## 9. Building a simple browser / Oddiy brauzer yaratish

![Relative redirect followed by rendering / Nisbiy redirect va sahifani ko'rsatish](images/diagrams/browser-redirect.svg)

[Editable browser diagram / Brauzer chizmasini tahrirlash](images/diagrams/browser-redirect.excalidraw)

| Step / Qadam | English | O'zbekcha |
|---|---|---|
| 1. URL | Split the scheme, hostname, port, path and query. For an empty path send a slash. The fragment stays in the browser. | Sxema, host nomi, port, yo'l va so'rov parametrlarini ajrating. Yo'l bo'sh bo'lsa, qiya chiziq yuboring. Fragment brauzerda qoladi. |
| 2. Connection / Ulanish | Resolve the host, connect to the port and establish TLS for HTTPS. Set a timeout. | Host manzilini toping, portga ulaning va HTTPS uchun TLS o'rnating. Kutish muddatini belgilang. |
| 3. Request / So'rov | Send the request line and Host header, including a non-default port when applicable. | So'rov qatori va Host sarlavhasini yuboring. Nostandart port bo'lsa, uni ham ko'rsating. |
| 4. Response / Javob | A single socket read may contain only part of a header or body. Read the framed message, bound its size and decode text using its charset. | Soketdan bir marta o'qilganda sarlavha yoki tananing bir qismi kelishi mumkin. Xabarni chegarasigacha o'qing, hajmini cheklang va matnni tegishli kodlashda oching. |
| 5. Navigation / Havolalar | Resolve Location and clicked links against the current page URL. Limit redirects. Pass the final URL to the HTML renderer as the base. | Location va bosilgan havolani joriy sahifa URL'iga nisbatan yeching. Redirect sonini cheklang. Yakuniy URL'ni HTML ko'rsatuvchiga asos sifatida bering. |
| 6. GUI | Fetch in a worker, deliver the result through a queue and update the page on the UI thread. Ignore an old response when a newer navigation has started. | So'rovni ishchi oqimda bajaring, natijani navbatga yozing va sahifani interfeys oqimida yangilang. Yangi o'tish boshlangan bo'lsa, eski javobni ko'rsatmang. |

```python
from urllib.parse import urljoin, urlsplit

url = "https://example.com:8443/books?id=27#reviews"
parts = urlsplit(url)
print(parts.hostname, parts.port, parts.path, parts.query)
# example.com 8443 /books id=27
print(urljoin(url, "/guide"))
# https://example.com:8443/guide
```

<a id="quic"></a>

## 10. QUIC and HTTP/3 / QUIC va HTTP/3

| Version / Versiya | English | O'zbekcha |
|---|---|---|
| HTTP/1.1 | Browsers can reuse TCP connections and open several in parallel. With pipelining, responses on one connection must arrive in request order. | Brauzer TCP ulanishini qayta ishlatishi va parallel ulanishlar ochishi mumkin. Pipelining'da bitta ulanishdagi javoblar so'rovlar tartibida kelishi kerak. |
| HTTP/2 | Frames from several streams share one TCP connection. A lost TCP segment can delay delivery of frames from any stream behind that gap. | Bir nechta oqim kadrlari bitta TCP ulanishidan o'tadi. TCP segmenti yo'qolsa, bo'shliqdan keyingi istalgan oqim kadrlari kutib qolishi mumkin. |
| HTTP/3 | HTTP uses QUIC streams over UDP with TLS 1.3. Loss on one stream can be repaired while another stream delivers available data. Streams still share congestion limits. | HTTP TLS 1.3 bilan himoyalangan QUIC oqimlarini UDP ustida ishlatadi. Bir oqimdagi yo'qotish tiklanayotganda boshqasi tayyor ma'lumotni uzata oladi. Oqimlar umumiy tirbandlik chegarasiga bo'ysunadi. |

**EN** When a phone moves from Wi-Fi to mobile data, its IP and port can change. QUIC connection IDs let endpoints recognize the connection on the new path. The new path must be validated for migration to succeed.

**UZ** Telefon Wi-Fi'dan mobil tarmoqqa o'tganda IP manzil va port o'zgarishi mumkin. QUIC ulanish identifikatorlari orqali tomonlar yangi yo'lda ham ulanishni taniydi. Ko'chish muvaffaqiyatli bo'lishi uchun yangi yo'l tekshiriladi.

<a id="security"></a>

## 11. Network security / Tarmoq xavfsizligi

**EN** Place controls where the relevant information is visible. A firewall can restrict source networks and ports. Network access control governs device admission, and a VPC separates network segments. A reverse proxy or WAF can inspect HTTP after TLS termination. The application still checks identity, permissions and input for every protected operation. An authenticated SSH tunnel can carry maintenance traffic to an internal service.

**UZ** Himoyani kerakli ma'lumot ko'rinadigan qatlamga joylashtiring. Tarmoqlararo ekran manba tarmoqlari va portlarni cheklaydi. NAC qurilmaning tarmoqqa kirishini boshqaradi, VPC esa tarmoq qismlarini ajratadi. TLS yakunlangach, reverse proxy yoki WAF HTTP so'rovini tekshira oladi. Ilova har bir himoyalangan amal uchun shaxsni, vakolatni va kiruvchi ma'lumotni tekshiradi. Autentifikatsiyalangan SSH tunneli ichki xizmatga texnik xizmat trafikini uzata oladi.

| Observation / Kuzatuv | Defensive interpretation / Himoya nuqtayi nazari |
|---|---|
| Unexpected certificate or HTTP downgrade / Kutilmagan sertifikat yoki HTTP'ga o'tish | Check the requested name, trust chain and HTTPS policy. HSTS helps browsers enforce HTTPS. / Host nomi, ishonch zanjiri va HTTPS siyosatini tekshiring. HSTS brauzerga HTTPS talabini qo'llashga yordam beradi. |
| Unexpected ARP or DNS mapping / ARP yoki DNS mosligi kutilganidan farq qiladi | Compare against known gateway and authoritative DNS data. Investigate configuration changes and possible spoofing. / Ma'lum shlyuz va vakolatli DNS ma'lumotlari bilan solishtiring. Sozlama o'zgarishi yoki soxtalashtirish ehtimolini tekshiring. |
| Large SYN backlog, UDP volume or many slow connections / SYN navbati, UDP hajmi yoki sekin ulanishlar soni oshishi | Compare traffic with normal demand. Apply connection deadlines, capacity limits and upstream filtering as appropriate. Distributed floods may involve botnets. / Trafikni odatiy yuklama bilan solishtiring. Holatga qarab ulanish muddatlari, sig'im chegaralari va yuqori tarmoqda filtrlashni qo'llang. Taqsimlangan ortiqcha trafik botnetlardan kelishi mumkin. |

<a id="backend"></a>

## 12. Backend infrastructure / Backend infratuzilmasi

**EN** Follow `GET /books/27`. A reverse proxy accepts the public connection, terminates TLS and routes the request to a healthy backend. A forward proxy acts on behalf of an outgoing client. Load balancers can use round robin for similar instances, weights for unequal capacity or least connections for uneven workloads.

**UZ** `GET /books/27` so'rovini kuzating. Reverse proxy tashqi ulanishni qabul qiladi, TLS'ni yakunlaydi va so'rovni ishlayotgan backendga uzatadi. Forward proxy tashqariga chiqayotgan mijoz nomidan ishlaydi. Yuk taqsimlagich o'xshash serverlarga navbat bilan, quvvati turlicha serverlarga vazn bo'yicha yoki yuklama notekis bo'lsa, faol ulanishlari eng kam serverga so'rov yuborishi mumkin.

![Layer 7 routing by request path / So'rov yo'liga qarab marshrutlash](images/diagrams/layer7-routing.png)

| Decision / Qaror | English | O'zbekcha |
|---|---|---|
| Cache / Kesh | Look up book 27 in Redis. On a miss, read the database and cache the result with an expiry. After an update, invalidate or refresh the key to limit stale reads. | 27-kitobni Redis'dan qidiring. Topilmasa, bazadan o'qing va natijani amal qilish muddati bilan keshlang. Yangilashdan keyin eskirgan javobni cheklash uchun kalitni o'chiring yoki yangilang. |
| Rate limit / So'rov limiti | Bound requests per client in a time window. A token bucket allows a limited burst. HTTP 429 can tell the client to slow down. | Vaqt oralig'ida har bir mijoz so'rovlarini cheklang. Token bucket qisqa muddatli ko'payishga ruxsat beradi. HTTP 429 mijozga so'rovlarni sekinlatishni bildirishi mumkin. |
| Circuit breaker / Zanjir uzgichi | Repeated dependency failures open the circuit. Requests fail quickly until a half-open trial succeeds and closes it again. | Bog'liq xizmatda takroriy xatolar bo'lsa, zanjir ochiladi. Sinov so'rovi o'tib zanjir yana yopilguncha so'rovlar tezda xato bilan yakunlanadi. |
| Minimal HTTP server | Accept a TCP connection, parse the request line and headers within size limits, read the framed body, dispatch the method and write a complete response. | TCP ulanishini qabul qiling, so'rov qatori va sarlavhalarni hajm chegarasida ajrating, xabar tanasini o'qing, metodni bajaring va to'liq javob yozing. |

### Following a request through a proxy / So'rovni proxy orqali kuzatish

**EN** An L4 balancer selects a backend for a transport connection. An L7 HTTP proxy can select a backend for each request using the host or path. For example, route `/images/` to a cache and `/orders/` to an application. A small reverse proxy first checks the request against policy, selects a healthy upstream, forwards the request with a deadline, then streams the response back. A timeout at the upstream and a local rate-limit rejection are different events in the logs. [Go proxy example](labs/go-proxy/proxy.go)

**UZ** L4 taqsimlagich transport ulanishi uchun backend tanlaydi. L7 HTTP proxy esa har bir so'rov uchun host yoki yo'lga qarab tanlay oladi. Masalan, `/images/` keshga, `/orders/` esa ilovaga uzatiladi. Kichik reverse proxy so'rovga kirish qoidalarini qo'llaydi, sog'lom ichki xizmatni tanlaydi, kutish muddatini belgilab so'rovni uzatadi va javob oqimini mijozga qaytaradi. Ichki xizmat javobining kechikishi bilan proxy'da limitdan oshish jurnalda alohida hodisa sifatida ko'rinadi. [Go proxy kodi](labs/go-proxy/proxy.go)

### Sharing capacity fairly / Xizmat sig'imini adolatli taqsimlash

**EN** A single busy tenant can consume a shared quota. With a token bucket per tenant, capacity 10 and refill 2/s, an idle tenant can send ten requests immediately, then regain one token every half second. A leaky-bucket queue instead releases work at a steady rate and rejects arrivals when full. If three proxy instances share a quota in Redis, refill, check and debit must be atomic. Otherwise two instances can both spend the same last token.

**UZ** Bitta faol mijoz umumiy kvotani tugatishi mumkin. Har bir mijozning token savati 10 ta token sig'dirsa va soniyasiga 2 ta token tiklansa, to'la savat bilan darhol 10 ta so'rov o'tadi. Keyin har yarim soniyada bitta token tiklanadi. Leaky bucket navbati ishni bir maromda chiqaradi va navbat to'lsa, yangi so'rovni rad etadi. Uchta proxy bitta Redis kvotasini ishlatsa, tokenni yangilash, tekshirish va yechish bitta atomar amal bo'lishi kerak. Aks holda ikki proxy oxirgi tokenni bir vaqtda ishlatishi mumkin.

<a id="journey"></a>

## 13. From the user to the server / Foydalanuvchidan servergacha

**EN** Consider a fresh HTTPS visit to `/books/27` over HTTP/1.1, with an edge proxy and no cached page. Each row identifies the next decision and the evidence available at that boundary.

**UZ** Brauzer HTTPS orqali HTTP/1.1 ishlatib, `/books/27` sahifasini birinchi marta ochsin. Oldinda edge proxy bor, sahifa keshda yo'q. Jadval har bir chegarada qaysi qaror qabul qilinishini va uni qanday tekshirishni ko'rsatadi.

| Stage / Bosqich | English | O'zbekcha |
|---|---|---|
| URL and DNS / URL va DNS | The browser splits host, path and query. The resolver supplies candidate addresses. Check DNS records and TTL when the wrong address appears. | Brauzer host, yo'l va parametrlarni ajratadi. Resolver ehtimoliy manzillarni beradi. Manzil kutilmagan bo'lsa, DNS yozuvlari va TTL'ni tekshiring. |
| Route and link / Marshrut va kanal | The host picks a route by destination prefix, typically the most specific match. On Ethernet it finds the next hop's link address using ARP for IPv4 or Neighbor Discovery for IPv6. Routers select the next hop again. | Host manzil prefiksiga mos marshrutni, odatda eng aniq moslikni tanlaydi. Ethernet'da keyingi tugun manzilini IPv4 uchun ARP, IPv6 uchun Neighbor Discovery orqali topadi. Har bir router keyingi tugunni yana tanlaydi. |
| TCP and TLS / TCP va TLS | A client port and server port identify the endpoints. TCP establishes the stream. TLS verifies the service identity and negotiates keys. A reused connection can skip this setup. | Mijoz va server portlari ulanish uchlarini belgilaydi. TCP oqimni ochadi. TLS xizmat nomini tekshiradi va kalitlarni kelishadi. Tayyor ulanish qayta ishlatilsa, bu bosqichlar takrorlanmasligi mumkin. |
| Edge and app / Chegara serveri va ilova | The proxy chooses an upstream and starts a deadline. The app authenticates, authorizes the book lookup, then reads cache or database. Propagate a request ID across these hops. | Proxy ichki xizmatni tanlab, kutish muddatini belgilaydi. Ilova mijozni va uning kitobni o'qish huquqini tekshiradi, keyin kesh yoki bazaga murojaat qiladi. Barcha bo'g'inlarda bir xil so'rov ID'sini uzating. |
| Return and render / Javob va sahifani ko'rsatish | The status and first response bytes reach the browser before the last byte. Parsing HTML can trigger more requests for CSS, scripts and images. The Network waterfall separates these from the original document. | Status va javobning ilk baytlari brauzerga oxirgi baytdan oldin keladi. HTML tahlili CSS, skript va rasmlar uchun yangi so'rovlar boshlashi mumkin. Network vaqt diagrammasi ularni asosiy hujjatdan ajratib ko'rsatadi. |

### Tools by question / Savolga qarab vosita tanlash

| Tool and example / Vosita va buyruq | Read the result / Natijani o'qish |
|---|---|
| `ip route get 192.0.2.1`, `ip neigh` | Linux route, interface and cached neighbor entries / Linux tanlagan yo'l, interfeys va qo'shni tugunlar keshi |
| `dig example.com AAAA`, `getent ahosts example.com` | Compare a DNS query with the OS name-service view / DNS javobini operatsion tizim nom xizmatining natijasi bilan solishtirish |
| `ping -c 3 127.0.0.1`, `traceroute example.com` | Echo RTT and responding hops. Missing replies can reflect filtering / Echo RTT va javob bergan tugunlar. Filtr sababli ayrim javoblar ko'rinmasligi mumkin |
| `ss -ltn`, `nc -vz 127.0.0.1 9001` | Is the port listening, and can a TCP connection open? / Port tinglayaptimi va TCP ulanishi ochiladimi? |
| `curl -v http://127.0.0.1:8080/hello` | Inspect the method, host, status and headers before looking at timings / Vaqtni tahlil qilishdan oldin metod, host, status va sarlavhalarni ko'rish |
| Wireshark, `tcp.port == 9001` | Filter local lab traffic and inspect the handshake and data direction / Lokal mashq trafikini filtrlab, kelishuv va uzatish yo'nalishini ko'rish |

```sh
curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total}\n' https://example.com/
```

**EN** These are cumulative seconds from curl's start. On a fresh direct connection, subtract TCP time from TLS time to estimate the TLS phase. Time to first byte also includes transit and upstream work. Use service logs or traces to separate application and database time.

**UZ** Qiymatlar curl ishga tushganidan boshlab o'tgan soniyalardir. Yangi bevosita ulanishda TLS qiymatidan TCP qiymatini ayirib, TLS bosqichi vaqtini taxmin qiling. Birinchi baytgacha vaqtga yo'ldagi kechikish va ichki xizmat ishi ham kiradi. Ilova va bazaga ketgan vaqtni jurnal yoki trace orqali ajrating.

<a id="build"></a>

## 14. Build a server and proxy / Server va proxy qurish

**EN** Build one request path with interchangeable implementations. The client calls the proxy on 8080. The proxy makes a separate TCP connection to the origin on 9001. Run commands from the repository root, choosing one origin and one proxy in separate terminals. Both origins implement a small GET-only HTTP/1.x service and close after each response.

**UZ** Bitta so'rov yo'lini turli tillardagi dasturlar bilan yig'amiz. Mijoz 8080-portdagi proxy'ga ulanadi. Proxy esa 9001-portdagi serverga alohida TCP ulanish ochadi. Buyruqlarni repo ildizidan bajaring. Alohida terminallarda bittadan server va proxy tanlang. Ikkala server ham HTTP/1.x orqali GET qabul qiladi va javobdan keyin ulanishni yopadi.

| Component / Qism | Run / Ishga tushirish | Design / Tuzilishi |
|---|---|---|
| [Python origin](labs/request-path/origin.py) | `python3 labs/request-path/origin.py` | Read bounded lines, find the blank line, route and serialize the response / Satrlarni chegara bilan o'qish, bo'sh satrni topish, yo'lni tanlash va javob baytlarini yozish |
| [Go origin](labs/request-path/origin.go) | `go run labs/request-path/origin.go` | TCP accept loop, one goroutine per connection, standard HTTP parser and explicit response framing / TCP qabul sikli, har ulanishga goroutine, standart HTTP parser va javob chegaralarini yozish |
| [Python reverse proxy](labs/request-path/proxy.py) | `python3 labs/request-path/proxy.py` | A fixed upstream, GET path and query forwarding, a 64 KiB text response limit / Bitta ichki server, GET yo'li va parametrlarini uzatish, matnli javobga 64 KiB chegara |
| [Go reverse proxy](labs/go-proxy/proxy.go) | `(cd labs/go-proxy && UPSTREAMS=http://127.0.0.1:9001 go run .)` | Middleware, round robin for multiple configured upstreams, streaming responses / Middleware, bir nechta ichki server uchun navbat bilan tanlash, oqimli javob |

```sh
curl -i http://127.0.0.1:9001/hello
curl -i 'http://127.0.0.1:8080/hello?lang=uz'
curl -i http://127.0.0.1:8080/missing
```

**EN** Expect 200 with six body bytes (`salom` plus a newline) for the first two requests, then 404. Stop only the origin and repeat the second request. A 502 now comes from the proxy because its upstream connection failed. The Go demo also has a five-request rate limit per window by default. A 429 is a separate outcome from a failed connection.

**UZ** Dastlabki ikki so'rov 200 va olti bayt (`salom` hamda yangi satr) qaytaradi. Uchinchi so'rov 404 qaytaradi. Faqat ichki serverni to'xtatib, ikkinchi so'rovni takrorlang. Endi ichki ulanish ochilmagani uchun 502 javobini proxy beradi. Go misolida standart limit har bir vaqt oralig'ida beshta so'rov. 429 limit ishlaganini anglatadi.

<a id="realtime"></a>

## 15. Real-time systems / Real vaqt tizimlari

| Topic / Mavzu | English | O'zbekcha |
|---|---|---|
| WebSocket | In a chat, either endpoint can send a message on an open WebSocket. Give messages IDs. On reconnect, the client can request messages after the last ID it saw. Bound the send queue for slow readers. | Chatda ochiq WebSocket orqali ikki tomon ham xabar yubora oladi. Xabarga ID bering. Qayta ulanganda mijoz oxirgi ko'rgan ID'dan keyingi xabarlarni so'rashi mumkin. Sekin o'quvchi uchun yuborish navbatini cheklang. |
| Service communication / Xizmatlararo aloqa | Checkout may need an immediate stock reservation via request and response. Sending the receipt can follow asynchronously. If a queue delivers the same order event twice, use its ID to prevent duplicate receipts. | Buyurtmani rasmiylashtirishda mahsulotni band qilish uchun darhol javob kerak bo'lishi mumkin. Chekni keyin navbat orqali yuborish mumkin. Buyurtma hodisasi ikki marta yetib kelsa, ID orqali takroriy chekni ajrating. |
| Tunneling / Tunnellash | A tunnel carries an inner stream over an outer connection. In a managed service link, authenticate both endpoints, restrict permitted destinations and close both sides when the session ends. The outer connection and inner service can fail independently. | Tunnel ichki ma'lumot oqimini tashqi ulanish orqali tashiydi. Boshqariladigan xizmatlar aloqasida ikkala uchni tekshiring, ruxsat etilgan manzillarni cheklang va seans tugaganda ikki tomonni ham yoping. Tashqi ulanish va ichki xizmat bir-biridan mustaqil ravishda ishdan chiqishi mumkin. |

### WebSocket room / WebSocket orqali suhbat

**EN** A browser starts an HTTP/1.1 WebSocket handshake. If the server accepts the upgrade it returns 101. The connection then carries frames in both directions. A text message may span frames, and a socket read may end in the middle of a frame. The library handles framing, masking and ping/pong. Our server handles room membership and broadcasts. Open a listening client before sending a message from another terminal.

**UZ** Brauzer HTTP/1.1 orqali WebSocket ulanishini so'raydi. Server o'tishni qabul qilsa, 101 qaytaradi. Endi ikkala tomon ham kadr yubora oladi. Bitta matnli xabar bir nechta kadrga bo'linishi, soketdan o'qish esa kadr o'rtasida tugashi mumkin. Kutubxona kadrlar, niqoblash va ping/pong bilan ishlaydi. Biz yozgan server suhbatga kirgan mijozlarni hisobga oladi va xabarni ularga tarqatadi. Avval tinglovchi mijozni oching, keyin boshqa terminaldan xabar yuboring.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'aiohttp>=3.9,<4'
.venv/bin/python labs/request-path/chat.py
```

```sh
# Terminal 2: listen / xabar kutish
.venv/bin/python labs/request-path/chat.py client
# Terminal 3: send / xabar yuborish
.venv/bin/python labs/request-path/chat.py client salom
```

**EN** Both clients should print `salom`. A disconnected client misses broadcasts. For a persistent room, store a sequence number with each message and let returning clients request the gap. With multiple servers, use a shared message feed to reach clients connected to other instances. [Room and client code](labs/request-path/chat.py)

**UZ** Ikkala mijozda ham `salom` chiqadi. Uzilgan mijoz o'sha paytdagi xabarlarni o'tkazib yuboradi. Tarix saqlanishi kerak bo'lsa, har bir xabarni tartib raqami bilan yozing va qayta ulangan mijozga yetishmagan qismini so'rash imkonini bering. Bir nechta serverga o'tganda boshqa nusxadagi mijozlarga ham xabar yetishi uchun umumiy xabar oqimini ishlating. [Chat serveri va mijoz kodi](labs/request-path/chat.py)

### Service boundaries and replay / Xizmatlar chegarasi va takroriy yetkazish

```text
Client                  Checkout :9100                    Stock :9101
  | GET /quote/27           |                                 |
  |------------------------>| GET /stock/27 + X-Request-ID    |
  |                         |-------------------------------->|
  |                         | 200 {"available": 3}            |
  | 200 {"in_stock": true,  |<--------------------------------|
  |      "item": 27}        |                                 |
  |<------------------------|                                 |
```

**EN** For a real synchronous hop, run the stock and checkout services in separate terminals and call checkout. It queries stock over HTTP, carries a request ID and returns JSON. Stop stock and repeat: checkout now returns 502. The read indicates current availability. An actual reservation would need an atomic inventory update. [Two-service HTTP example](labs/request-path/services.py)

**UZ** Haqiqiy sinxron chaqiruv uchun ombor va buyurtma xizmatlarini alohida terminallarda ishga tushiring, so'ng buyurtma xizmatiga murojaat qiling. U omborga HTTP orqali so'rov ID'sini uzatadi va JSON qaytaradi. Ombor xizmatini to'xtatib takrorlang: endi 502 keladi. Bu o'qish mahsulotning hozir borligini bildiradi. Uni band qilish uchun qoldiqni atomar o'zgartirish kerak. [Ikki xizmatning HTTP kodi](labs/request-path/services.py)

```sh
# Terminal 1
python3 labs/request-path/services.py stock
# Terminal 2
python3 labs/request-path/services.py checkout
# Terminal 3
curl -i http://127.0.0.1:9100/quote/27
# {"item": 27, "in_stock": true}
```

**EN** Match the response's `X-Request-ID` to both terminal logs. A successful request produces one stock lookup and one quote. If stock refuses the connection, checkout returns 502. If stock accepts but takes too long to respond, checkout returns 504. In both cases the caller gets an explicit failure rather than an incorrect stock count.

**UZ** Javobdagi `X-Request-ID` qiymatini ikkala terminal jurnalidan toping. Muvaffaqiyatli so'rovda ombor bir marta tekshiriladi va mijoz bitta javob oladi. Ombor ulanishni rad etsa, checkout 502 qaytaradi. Ulanishni qabul qilib, belgilangan vaqtda javob bermasa, checkout 504 qaytaradi. Shu tariqa mijoz ombor haqidagi xatoni zaxira tugaganidan ajrata oladi.

### Asynchronous delivery / Asinxron yetkazish

**EN** Checkout needs a stock reservation before it confirms an order. Give that synchronous call a deadline within the caller's remaining time budget. If a reply is lost after reservation, reconcile using the same order ID. A receipt can arrive later. Commit the order and an outbox event together, then have a worker deliver the event. A crash between the receipt commit and the delivery acknowledgement can cause redelivery.

**UZ** Buyurtmani tasdiqlashdan oldin ombor mahsulotni band qilishi kerak. Bu sinxron chaqiruvga mijozda qolgan vaqtdan qisqaroq muddat bering. Mahsulot band qilinganidan keyin javob yo'qolsa, o'sha buyurtma ID'si bilan holatni aniqlang. Chek keyinroq kelishi mumkin. Buyurtma va yuboriladigan hodisani bitta tranzaksiyada yozing, keyin ishchi jarayon hodisani yetkazsin. Chek saqlanganidan keyin tasdiq yo'qolsa, hodisa takror kelishi mumkin.

```sh
python3 labs/request-path/outbox.py
# delivery 1: 1 receipt(s) created
# delivery 2: 0 receipt(s) created
```

**EN** The demo uses two independent SQLite stores and simulates message delivery in one process. A unique event ID on the receiving side makes the second delivery harmless. To diagnose a delayed receipt, follow one order ID across the request log, pending outbox and receipt store. [Transaction and replay code](labs/request-path/outbox.py)

**UZ** Misol ikkita mustaqil SQLite bazasini ishlatadi va xabar yetkazishni bitta jarayonda modellashtiradi. Qabul qiluvchida hodisa ID'si noyob bo'lgani uchun takroriy yetkazish ikkinchi chek yaratmaydi. Chek kechiksa, bir xil buyurtma ID'sini so'rov jurnali, yuborilmagan hodisalar va cheklar bazasidan qidiring. [Tranzaksiya va takroriy yetkazish kodi](labs/request-path/outbox.py)

### Build a local tunnel / Lokal tunnelni noldan qurish

```text
curl -> TCP 127.0.0.1:9081 -> [length | bytes] -> Unix socket
                                                       |
       HTTP origin 127.0.0.1:9001 <- decoded TCP bytes <-+
```

**EN** Start either origin from section 14. The tunnel inlet takes bytes from the client and sends frames through a private Unix socket. The outlet reads the two-byte big-endian length, reads exactly that many bytes and forwards them to the fixed origin. Replies take the same path in reverse. A zero-length frame closes the sending half so that a client can finish writing and still read a reply. This local Unix exercise uses Python 3.11+ and a 15-second session deadline.

**UZ** 14-bo'limdagi serverlardan birini ishga tushiring. Tunnel kirishi mijoz baytlarini olib, yopiq Unix soketi orqali kadr qilib uzatadi. Chiqish tomoni avval ikki baytli uzunlikni katta bayt birinchi tartibda o'qiydi, keyin shuncha baytni belgilangan ichki serverga beradi. Javob teskari yo'nalishdan qaytadi. Nol uzunlikdagi kadr faqat yuborish tomonini yopadi. Shu tariqa yozishni tugatgan mijoz ham javobni o'qiy oladi. Bu lokal Unix mashqida Python 3.11+ va har bir seans uchun 15 soniyalik muddat ishlatiladi.

```sh
python3 labs/request-path/tunnel.py
# Another terminal / Boshqa terminal
curl -i http://127.0.0.1:9081/hello
```

**EN** The expected response is 200 with the body `salom`. The tunnel forwards bytes without interpreting the HTTP path. The reverse proxy in section 14 parses the request and can make routing decisions from it. [Tunnel encoder, decoder and relay](labs/request-path/tunnel.py)

**UZ** Kutilgan javob 200, tanasi esa `salom`. Tunnel HTTP yo'lini tahlil qilmasdan baytlarni uzatadi. 14-bo'limdagi reverse proxy esa so'rovni tahlil qiladi va yo'liga qarab xizmat tanlay oladi. [Tunnel kodi](labs/request-path/tunnel.py)

<a id="wrk"></a>

## 16. Benchmark with wrk / wrk bilan yuklamani o'lchash

**EN** Start with a single successful request and a short baseline on your local origin. A load test measures behavior at a chosen demand. A stress test increases demand in controlled steps to find where latency, errors or throughput change. Record that transition as well as the peak. Stop the run if the machine or service exceeds the limits chosen for the experiment.

**UZ** Lokal serverda avval bitta muvaffaqiyatli so'rov yuboring, keyin kichik yuklama bilan boshlang. Yuklama testi tanlangan yuk ostidagi holatni o'lchaydi. Stress testda yuk bosqichma-bosqich oshiriladi va qayerda kechikish, xato yoki o'tkazish tezligi o'zgarishi topiladi. Eng katta qiymat bilan birga shu burilish nuqtasini ham yozing. Tajribada belgilangan resurs yoki xizmat chegarasiga yetganda sinovni to'xtating.

```sh
# Section 14 local origin / 14-bo'limdagi lokal server
curl -i http://127.0.0.1:9001/hello
wrk -t1 -c2 -d1s http://127.0.0.1:9001/hello
wrk -t1 -c4 -d5s --latency http://127.0.0.1:9001/hello
```

**EN** In the recorded Express.js and Go comparison, each server ran separately at the same local address. The recorded command was:

**UZ** Quyidagi Express.js va Go o'lchovida serverlar bir xil lokal manzilda navbat bilan ishlagan. Ishlatilgan buyruq:

```sh
wrk -t4 -c400 -d30 http://localhost:8080
```

| Flag / Parametr | English | O'zbekcha |
|---|---|---|
| `-t4` | Four client-side load-generator threads. | Yuk yuboradigan klientda to'rtta oqim ishlaydi. |
| `-c400` | 400 total concurrent connections shared across those threads. | Jami 400 parallel ulanish to'rtta oqimga taqsimlanadi. |
| `-d30` | Target run duration of 30 seconds. Use the printed elapsed time for rates. | Sinov davomiyligi 30 soniya. Tezlik uchun chiqishdagi haqiqiy vaqtni oling. |
| `--latency` | Add percentile detail in a new run. | Yangi sinovda kechikish percentillarini ham chiqaring. |

![Original terminal output for the local Express.js and Go runs / Express.js va Go lokal sinovlarining terminal natijasi](images/diagrams/express-go-wrk.png)

| Observed metric / O'lchov | Express.js | Go |
|---|---:|---:|
| Completed requests / Tugallangan so'rovlar | 248,050 | 5,586,256 |
| Elapsed / O'tgan vaqt | 30.04 s | 30.10 s |
| Requests per second / Soniyadagi so'rovlar | 8,257.52 | 185,605.75 |
| Average latency / O'rtacha kechikish | 50.74 ms | 2.60 ms |
| Maximum observed latency / Eng katta kechikish | 1.99 s | 42.20 ms |
| Reported timeouts / Qayd etilgan timeout | 214 | 0 |

**EN** For these two runs the Go endpoint completed about 22.5 times as many requests per second. The screenshot gives the overall `Requests/sec` below the thread statistics. It also shows different transfer totals. To interpret the gap, compare status, payload and headers, keep-alive behavior, worker count, CPU use and versions. Both runtimes have garbage collection. Profiling is needed to attribute a bottleneck to the event loop, scheduling or application code. The original handlers and hardware settings are unspecified, so the screenshot is a recorded observation.

**UZ** Shu ikki sinovda Go endpointi soniyasiga taxminan 22.5 baravar ko'p so'rovni tugatgan. Umumiy `Requests/sec` qiymati terminalda oqimlar statistikasidan pastda turadi. Uzatilgan jami ma'lumot hajmi ham farq qiladi. Sababini aniqlash uchun status, javob tanasi va sarlavhalari, keep-alive, worker soni, CPU sarfi va versiyalarni solishtiring. Ikkala runtime'da ham garbage collector bor. Tor joy event loop, rejalashtirish yoki ilova kodida ekanini ajratish uchun profil kerak. Asl handlerlar va apparat sozlamalari berilmagan. Jadval skrinshotdagi o'lchovni ifodalaydi.

**EN** To compare your own implementations, use the same endpoint, response bytes and connection policy. Warm up each server, alternate their run order and repeat each configuration. Keep successful statuses, timeout and other errors alongside RPS and p95/p99. The teaching origins in section 14 close each response, so their timings include fresh connections. Running the load generator on the same host also shares CPU capacity with the server.

**UZ** O'z dasturlaringizni solishtirganda endpoint, javob baytlari va ulanish siyosatini bir xil qiling. Har bir serverni avval qizdiring, ishga tushirish tartibini almashtiring va har bir holatni takrorlang. RPS va p95/p99 yonida muvaffaqiyatli statuslar, timeout hamda qolgan xatolarni ko'rsating. 14-bo'lim serverlari javobdan keyin ulanishni yopadi, shuning uchun yangi ulanish ochish vaqti ham o'lchanadi. Yuk yuboruvchi klient server bilan bir mashinada bo'lsa, ular CPU'ni bo'lishadi.

## Reading and illustration credits / Manbalar

- [TCP](https://www.rfc-editor.org/rfc/rfc9293), [DNS](https://www.rfc-editor.org/rfc/rfc1034), [HTTP](https://www.rfc-editor.org/rfc/rfc9110), [TLS](https://www.rfc-editor.org/rfc/rfc8446), [QUIC](https://www.rfc-editor.org/rfc/rfc9000), [WebSocket](https://www.rfc-editor.org/rfc/rfc6455).
- Layer 7 routing illustration / Layer 7 marshrutlash rasmi: [ByteByteGo](https://blog.bytebytego.com/p/how-databricks-implemented-intelligent).
- Client-server and P2P illustration from the author's study notes / Client-server va P2P rasmi muallifning o'quv qaydlaridan olindi.
