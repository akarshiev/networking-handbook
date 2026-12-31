# Networking notes / Networking bo'yicha qaydlar

Abdukarim Qarshiyev

**EN** When you open a page, the browser sends a request and the server returns a response. Follow one exchange from the browser's socket to the backend service, then run the examples to see what happens at each step.

**UZ** Brauzerda manzilni ochdingiz. Sahifa ekranga qanday keladi? Brauzer sahifani so'raydi, server esa uni qaytaradi. So'rayotgan dastur *client*, u yuborgan so'rov *request*, server qaytargan javob esa *response* deyiladi. Shu bitta almashinuvni boshidan oxirigacha kuzatamiz.

## Learning roadmap / O'qish rejasi

- [ ] Locate the two ends of a connection / Connection'ning ikki uchini aniqlang (1-2).
- [ ] Trace how bytes reach the browser / Baytlarning brauzergacha yetib borishini kuzating (3-7).
- [ ] Read an API response and follow a redirect / API response'ni o'qing va redirect qayerga olib borishini kuzating (8-9).
- [ ] Compare transports and trace a backend request / Transport protokollarini solishtiring va backend'dagi request yo'lini kuzating (10-12).
- [ ] Trace the request, build the server, run service-to-service calls and measure the result / So'rovni kuzating, serverni quring, xizmatlarni ulang va natijani o'lchang (13-16).

## Practice roadmap / Mashqlar

- [ ] Run the local HTTP exercise in section 6. Identify the status line, headers and first byte of the body. / 6-bo'limdagi lokal HTTP mashqini bajaring. Status line, header'lar va body'ning birinchi baytini toping.
- [ ] In the TCP diagram, predict the ACK for five data bytes instead of three. / TCP chizmasida uch bayt o'rniga besh bayt uzatilsa, ACK qiymatini hisoblang.
- [ ] Compare two DNS answers and their remaining TTL in section 5. / 5-bo'limda ikkita DNS javobi va ularning qolgan TTL qiymatini solishtiring.

## Contents / Mundarija

1. [Linux, terminals and sockets / Linux, terminal va socket](#linux)
2. [Network models and addressing / Client-server, P2P va IP manzillar](#models)
3. [TCP and reliable delivery / TCP va ishonchli uzatish](#tcp)
4. [UDP datagrams / UDP datagram qanday uzatiladi?](#udp)
5. [DNS and caching / DNS va cache](#dns)
6. [HTTP requests and responses / HTTP request va response](#http)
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

## 1. Linux, terminals and sockets / Linux, terminal va socket

**EN** A process is a running program. Linux gives it a small integer, called a file descriptor (FD), for each open file, pipe or socket. A pipe connects one process's output to another's input. A socket lets a process communicate with another endpoint. In a shell, descriptors 0, 1 and 2 usually refer to standard input, output and error.

**EN** A TCP server waits on a listening socket. Each successful `accept()` returns a separate descriptor for one client connection. If the server forgets to close descriptors, it can run out even while memory is available.

**UZ** Linux'da ishlayotgan dastur *process* deyiladi. U tarmoqqa *socket* orqali ulanadi. Linux ochiq fayl yoki socket bilan ishlash uchun dasturga raqam beradi. Bu raqam *file descriptor* (FD) deyiladi. Masalan, buyruqlarni bajaradigan shell odatda 0 dan o'qiydi (stdin), natijani 1 ga (stdout), xatoni 2 ga (stderr) yozadi. Ikki dastur orasida *pipe* ochsangiz, birining chiqishi ikkinchisining kirishiga ulanadi.

**UZ** TCP ikki tomon o'rtasida baytlarni tartib bilan yetkazadigan protokol. Server yangi ulanishlarni *listening socket* orqali kutadi. Ulanish tayyor bo'lganda `accept()` serverga aynan o'sha client bilan ishlash uchun alohida FD beradi. Ish tugagach, uni yopish kerak. Ochiq FD soni limitga yetsa, xotira hali yetarli bo'lsa ham yangi ulanish ochilmaydi.

| Command / Buyruq | What to look for / Nimaga qarash kerak |
|---|---|
| `pwd`, `ls -l`, `cd` | Working directory, file permissions and navigation / Lokal katalog, fayl ruxsatlari va kataloglar orasida o'tish |
| `less app.log`, `rg 'timeout' app.log` | Read a log and locate matching lines / Log faylini o'qish va kerakli satrni topish |
| `ss -ltn` | Listening TCP sockets with numeric ports / Server qaysi portda (xizmat raqamida) ulanish kutayotganini ko'rish |
| `ls /proc/$$/fd`, `ulimit -n` | Shell descriptors and the current soft limit / Shell ochgan FD'lar va ularning amaldagi chegarasi (soft limit) |
| `ps -p $$`, `tmux ls` | Current shell process and saved terminal sessions / Shell process'i va mavjud tmux session'lar |

<a id="models"></a>

## 2. Network models and addressing / Client-server, P2P va IP manzillar

![Client-server and peer-to-peer topologies / Client-server va P2P topologiyalari](images/diagrams/client-server-peers.png)

**EN** In the left picture each device receives data from the server. On the right, peers can forward parts they already hold. A peer may therefore act as both client and server. A hybrid design can use a central directory to find peers while leaving data transfer to the peers.

**UZ** Chapdagi rasmda fayl hammaga bitta serverdan keladi. O'ngdagi rasmda esa faylning bir qismini olgan qurilma uni boshqalarga yuboradi. Bunday ishtirokchi *peer*, almashinuv usuli esa *peer-to-peer* (P2P) deyiladi. Ikki usul birga ham ishlaydi. Masalan, server orqali boshqa peer manzilini topasiz, faylni esa o'sha qurilmadan olasiz.

### One packet, several addresses / Frame va packet ichidagi manzillar

**EN** In OSI terms, bits travel over the physical medium, a link frame reaches the next hop, an IP packet identifies the destination and a transport header identifies the port. Presentation, session and application functions sit above transport. On Ethernet, ARP resolves the next hop's IPv4 address to a MAC address. For an off-subnet destination that is normally the gateway's MAC. DHCP can lease an IP address, prefix, gateway and DNS settings. Static configuration supplies them directly.

**UZ** Tarmoq protokoli - ikki tomon xabarni qanday yozish va o'qishni kelishib olgan qoidalar. Bu qoidalar qatlamlarga bo'linadi. Masalan, IP ma'lumotni bir tarmoqdan boshqasiga *packet* deb ataladigan bo'lakda olib boradi. Har bir qavat o'ziga kerakli xizmat ma'lumotini qo'shadi. Bu qism *header* deyiladi. IP packet ichida oxirgi qurilmaning IP manzili bor. TCP header ichidagi *port* o'sha qurilmada qaysi xizmatga murojaat qilinayotganini bildiradi.

**UZ** Ethernet esa packet'ni shu yo'ldagi keyingi qurilmagacha olib boradi. Shu bo'g'inda uzatiladigan birlik *frame* deyiladi. Undagi MAC manzil yonma-yon turgan qurilmalardan qaysi biri frame'ni olishini bildiradi. IPv4 tarmog'ida IP manzildan shu MAC manzilini topish uchun ARP ishlatiladi. Masalan, server boshqa tarmoqda bo'lsa, birinchi frame tarmoqdan chiqish yo'lini beradigan router'ga (*gateway*) boradi. DHCP - qurilmaga IP manzil va tarmoq sozlamalarini avtomatik beradigan protokol.

```text
Client                 NAT/PAT gateway          Server
192.168.1.8:52101  ->  203.0.113.7:61001  ->  198.51.100.4:443
```

**EN** The OS selects an ephemeral source port. TCP distinguishes connections by the two IP addresses and two ports. PAT records the translation so replies reach the same client. Port forwarding adds a configured mapping for incoming traffic, for example public port 8443 to an internal service on 443.

**UZ** Chizmada client 52101-portdan serverning 443-portiga ulanadi. Client uchun vaqtincha tanlangan port *ephemeral port* deyiladi. TCP ulanishni ikki uchidagi IP manzil va port orqali taniydi.

**UZ** Gateway ichki manzilni tashqi manzilga almashtirishi mumkin. Bunga network address translation (NAT) deyiladi. Port address translation (PAT) usulida port ham hisobga olinadi: chizmadagi 52101 tashqarida 61001 bo'lib ko'rinadi. Gateway shu moslikni saqlaydi, shuning uchun kelgan javobni kerakli client'ga qaytara oladi. *Port forwarding* esa oldindan yozilgan qoida. Masalan, tashqi 8443-portga kelgan ulanishni ichki serverning 443-portiga yuborish mumkin.

### Choose the next hop / Next hop qanday tanlanadi?

**EN** The address `192.0.2.18/27` has a 27-bit network prefix. Its subnet spans .0 through .31, with .0 as the network address and .31 as the IPv4 broadcast address. To send to .28, the host uses ARP to find that peer's MAC address.

**EN** To send to .34, the host consults its routing table. If the next hop is the gateway at .1, the Ethernet frame goes to the gateway's MAC address. The IP packet inside still has .34 as its destination. A switch forwards frames within a VLAN. A router forwards packets between subnets.

**UZ** `192.0.2.18/27` manzilida `/27` tarmoq uchun ajratilgan 27 bitni bildiradi. Shu bitlari bir xil manzillar bitta *subnet* ichida. Bu misolda diapazon .0 dan .31 gacha: .0 subnet manzili, .31 esa shu subnet'dagi barchaga yuborish uchun broadcast manzilidir.

**UZ** .28 shu subnet'da, demak qurilma uning MAC manzilini ARP orqali topib, frame'ni bevosita unga beradi. .34 boshqa subnet'da. Qurilma yo'llar jadvalidan (*routing table*) packet'ni kimga uzatishni bilib oladi. Agar keyingi qurilma (*next hop*) .1 bo'lsa, frame .1 ning MAC manziliga ketadi. Ichidagi IP packet esa hamon .34 ga mo'ljallangan. Switch mahalliy tarmoq ichida frame'larni, router esa tarmoqlar orasida packet'larni uzatadi.

```python
from ipaddress import ip_interface, ip_address
host = ip_interface("192.0.2.18/27")
print(host.network, host.network.broadcast_address)  # 192.0.2.0/27 192.0.2.31
print(ip_address("192.0.2.34") in host.network)     # False
```

<a id="tcp"></a>

## 3. TCP and reliable delivery / TCP va ishonchli uzatish

![TCP handshake and cumulative acknowledgement / TCP handshake va cumulative ACK](images/diagrams/tcp-sequence.svg)

[Editable TCP diagram / TCP chizmasini tahrirlash](images/diagrams/tcp-sequence.excalidraw)

**EN** TCP delivers bytes to the application in order. A segment carries part of that stream across the network. To open a connection, the peers exchange three messages: SYN, SYN-ACK and ACK. This is the TCP handshake. Each peer chooses its own starting sequence number. An acknowledgement (ACK) tells the sender which sequence number the receiver expects next.

**EN** In the diagram, the client's SYN uses sequence number 100. The first three data bytes take numbers 101, 102 and 103. The server replies with `ACK 104`. If the client had sent five bytes, the reply would be `ACK 106`. Later, FIN says one side has finished sending. RST aborts the connection.

**UZ** TCP ilovaga baytlarni yuborilgan tartibda beradi. Ilova ko'radigan shu ketma-ketlik *byte stream* deyiladi. Tarmoqda esa TCP ularni bo'laklab yuboradi. Har bir bo'lak - *segment*. Ulanish uch xabar bilan boshlanadi: SYN, SYN-ACK va ACK. Bu *TCP handshake* deyiladi. SYN boshlang'ich *sequence number*ni, ya'ni baytlarni qaysi raqamdan sanashni bildiradi. ACK esa qabul qiluvchi keyin qaysi raqamni kutayotganini aytadi.

**UZ** Chizmada client SYN bilan 100-raqamni ishlatgan. Shuning uchun dastlabki uch bayt 101, 102 va 103 bo'ladi. Serverning `ACK 104` javobini «103 gacha oldim, endi 104 ni kutyapman» deb o'qing. Agar besh bayt kelganida, javob `ACK 106` bo'lardi. Har bir tomon o'z raqamlarini alohida sanaydi. FIN bir tomon yuborishni tugatganini bildiradi. RST esa ulanishni uzadi.

| Concept / Tushuncha | English | O'zbekcha |
|---|---|---|
| Header and checksum / Header va checksum | A flag marks an action such as SYN or FIN. The TCP header also carries ports, sequence and ACK numbers, the receive window and a checksum to detect accidental corruption. | Flag segmentning vazifasini bildiradi. Masalan, SYN ulanishni boshlaydi. Header ichida portlar va bayt raqamlaridan tashqari *checksum* ham bor. Shu qiymat orqali segment yo'lda buzilganini aniqlash mumkin. |
| RTT and loss / RTT va packet loss | Round-trip time (RTT) measures a trip out and back. TCP uses RTT estimates to set its retransmission timeout. | Round-trip time (RTT) - ma'lumot borib, tasdiq qaytguncha o'tgan vaqt. TCP shu o'lchovdan *timeout*, ya'ni qayta yuborishdan oldin qancha kutishni hisoblashda foydalanadi. |
| MTU, MSS, PMTUD | MTU limits the IP packet size on a link. MSS limits TCP data bytes per segment. With MTU 1500 and 20-byte IPv4 and TCP headers, 1460 data bytes fit. Options and tunnels can leave less room. Path MTU discovery (PMTUD) finds a usable size along the route. | MTU bu bo'g'indan o'ta oladigan IP packet hajmini, MSS esa bitta TCP segmentdagi ma'lumot hajmini cheklaydi. MTU 1500 bayt bo'lsa, 20 baytlik IPv4 va 20 baytlik TCP header'dan keyin 1460 bayt qoladi. Qo'shimcha header'lar bu joyni kamaytiradi. PMTUD butun yo'lga mos packet hajmini aniqlash usuli. |
| Buffers and flow control / Buffer va flow control | A buffer temporarily holds data. The receiver advertises its available space as the receive window. If the application reads too slowly, the window can drop to zero. | *Buffer* - baytlar vaqtincha turadigan xotira. Qabul qiluvchi *receive window* orqali yana qancha baytga joy borligini bildiradi. Ilova sekin o'qib, joy qolmasa, bu qiymat nolga tushadi. |
| Congestion and slow start / Congestion control va slow start | The congestion window limits how much unacknowledged data the sender puts on the network. During slow start it grows quickly as ACKs arrive. The congestion control algorithm adjusts it as network conditions change. | *Congestion window* jo'natuvchi qancha ma'lumotni hali tasdiq olmasdan yubora olishini cheklaydi. *Slow start* paytida ACK kelgani sari bu limit tez o'sadi. Keyin uni tarmoq holatiga qarab congestion control algoritmi o'zgartiradi. |
| Head-of-line blocking / Head-of-line blocking | A gap delays delivery of later bytes on the same stream until the gap is filled. | TCP stream'da bir bayt yetishmasa, undan keyingi baytlar allaqachon kelgan bo'lsa ham ilova ularni kutadi. Bu head-of-line blocking deyiladi. |
| TCP Fast Open | When both ends support it, a returning client can include data in its SYN. Applications must account for possible replay of early data. | Ikkala tomon TCP Fast Open'ni qo'llasa, qayta ulanayotgan client SYN bilan birga data yuborishi mumkin. Ilova bu data takror kelishi mumkinligini hisobga olishi kerak. |

### Small writes and delayed ACKs / Nagle's algorithm va delayed ACK

**EN** Suppose the client writes a length prefix and then a two-byte command. TCP may send both writes in one segment. Nagle's algorithm can hold a small write while earlier data awaits acknowledgement.

**EN** The receiver may also delay its ACK briefly, hoping to include it in a reply. If it needs the rest of the command to reply, both ends can end up waiting. Try writing the whole command at once. Then compare latency and segment counts with and without `TCP_NODELAY`, the option that disables Nagle's algorithm.

**UZ** Client buyruq uzunligini yozdi, keyin buyruqning o'zini yozdi. TCP ikkala yozuvni bitta segmentda yuborishi mumkin. Oldingi segment uchun ACK hali kelmagan bo'lsa, *Nagle's algorithm* kichik yozuvni biroz ushlab turishi mumkin.

**UZ** Qabul qiluvchi ham ACK'ni darhol yubormasligi mumkin. Masalan, uni o'z javobiga qo'shib yuborish uchun kutadi. Bu *delayed ACK*. Agar javob berish uchun buyruqning qolgan qismi kerak bo'lsa, ikkala tomon ham kutib qoladi. Avval butun buyruqni bir marta yozib ko'ring. Keyin Nagle algoritmini o'chiradigan `TCP_NODELAY` sozlamasi bilan va usiz javob vaqtini (*latency*) hamda segmentlar sonini solishtiring.

### Listening backlog / Listening socket va accept queue

**EN** On Linux, a connection can complete its handshake before the application calls `accept()`. It waits in the accept queue. The listen backlog limits how many completed connections can wait there. A larger queue can absorb a burst. If it keeps growing, compare how fast connections arrive with how fast the application accepts them. Linux tracks incomplete handshakes separately.

**UZ** Handshake tugadi, lekin server hali `accept()` chaqirmadi. Linux bunday ulanishni *accept queue* ichida kutdiradi. *Backlog* shu navbat qancha ulanishni sig'dira olishini belgilaydi. Navbatni kattalashtirish birdaniga ko'p client kelganda yordam beradi. Navbat doim o'ssa, server bir soniyada nechta ulanishni qabul qilayotganini tekshiring. Handshake tugamagan ulanishlar alohida hisoblanadi.

<a id="udp"></a>

## 4. UDP datagrams / UDP datagram qanday uzatiladi?

**EN** UDP preserves message boundaries. Two sends produce two datagrams. Each may arrive, arrive late, be duplicated or disappear independently. The UDP header has source and destination ports, length and checksum. An application that needs retries, ordering or congestion control must arrange them. DNS commonly uses UDP for small queries. QUIC adds reliable streams over UDP.

**UZ** UDP har bir xabarni alohida yuboradi. Shu xabar *datagram* deyiladi. Ikkita datagram yuborsangiz, ikkinchisi avval kelishi mumkin. Biri yo'qolishi yoki ikki marta kelishi ham mumkin. UDP header ichida portlar, uzunlik va checksum bo'ladi. Ilovaga tartib yoki qayta yuborish kerak bo'lsa, bu ishni UDP ustida ishlaydigan protokol bajaradi. Masalan, QUIC - UDP ustida ishlaydigan transport protokoli. U baytlarni har bir oqim ichida tartib bilan yetkazadi. Domen nomini IP manzilga bog'laydigan DNS xizmati ham kichik so'rovlar uchun ko'pincha UDP ishlatadi.

<a id="dns"></a>

## 5. DNS and caching / DNS va cache

![Resolver follows referrals / Resolver yo'llanmalar orqali javobni topadi](images/diagrams/dns-lookup.svg)

[Editable DNS diagram / DNS chizmasini tahrirlash](images/diagrams/dns-lookup.excalidraw)

**EN** A recursive resolver looks up a name on the client's behalf. First it checks its cache for a usable answer. If it has no cached answer or referrals, it can ask a root server where to find the top-level domain (TLD) server. The TLD server points it to an authoritative server for the domain. That server supplies the record. These step-by-step lookups are called iterative queries.

**UZ** `www.example.com` qaysi IP manzilga tegishli? Client bu savolni javobni uning o'rniga izlab beradigan serverga (*recursive resolver*) yuboradi. Oldingi javob vaqtincha saqlangan joy *cache* deyiladi. Javob shu yerda bo'lsa, izlash tugaydi.

**UZ** Cache bo'sh bo'lsa, resolver avval *root server*dan `.com` uchun qaysi serverga borishni bilib oladi. Keyin `.com` serveridan `example.com` yozuvlariga javob beradigan *authoritative server* manzilini oladi. Oxirgi server kerakli yozuvni (*DNS record*) beradi. Har safar keyingi serverni so'rab borish *iterative query* deyiladi. Yo'lning bir qismi cache'da bo'lsa, resolver o'sha yerdan davom etadi.

| Record / DNS record | English | O'zbekcha |
|---|---|---|
| A / AAAA | IPv4 / IPv6 address | A record IPv4 manzilini, AAAA record IPv6 manzilini beradi. |
| CNAME | An alias for another DNS name. | Bir nom uchun boshqa nomni ko'rsatadi. Masalan, saytning qisqa nomi shu record orqali asosiy nomiga bog'lanishi mumkin. |
| MX | Mail exchanger and preference | Domen pochtasini qabul qiladigan mail server va uning priority qiymatini beradi. |
| NS / SOA | Zone name servers / zone authority metadata | NS zonaga xizmat qiladigan name server'larni, SOA esa zona haqidagi boshqaruv ma'lumotlarini beradi. |
| TXT / PTR | Text metadata / reverse lookup | TXT matn saqlaydi. PTR esa reverse lookup uchun IP manzildan nomni topishga yordam beradi. |

```sh
dig +noall +answer example.com A
dig +noall +answer example.com A
dig +trace example.com
nslookup -type=MX example.com
```

**EN** Read a `dig` answer from left to right as name, remaining TTL in seconds, class, type and value. Different caches can return different answers during a DNS change because their earlier TTLs expire at different times. A shorter remaining TTL on the second query is consistent with a cache hit. Equal values alone do not establish a cache miss.

**UZ** *Time to live* (TTL) DNS javobini cache'da qancha vaqt saqlash mumkinligini bildiradi. `dig` natijasidagi qatorni chapdan o'ngga o'qing: nom, qolgan TTL (soniyada), class, type va qiymat. Domenning IP manzili yangilanganda bitta resolver yangi IP'ni, boshqasi hali eski IP'ni berishi mumkin. Sababi eski javoblarning muddati turli paytda tugaydi. Buyruqni qayta bajarganda TTL kamayishi cache ishlaganiga mos keladi. Faqat ikkita bir xil TTL qiymatiga qarab aniq xulosa chiqarib bo'lmaydi.

<a id="http"></a>

## 6. HTTP requests and responses / HTTP request va response

**EN** An HTTP request names a method and a target. For example, `GET /hello.txt` asks for a file. The response includes a status code and headers. It may also carry a body, such as the file contents. In HTTP/1.1, a blank line marks the end of the headers. A 404 means an HTTP server answered. Check the path first. A refused TCP connection fails before HTTP begins.

**UZ** HTTP request ichidagi *method* bajariladigan amalni, *path* esa qaysi resurs kerakligini bildiradi. Masalan, `GET /hello.txt` serverdan shu faylni so'raydi. Javobdagi *status code* natijani bildiradi. Header'lar javob haqida ma'lumot beradi. *Body* - javobning asosiy mazmuni, masalan fayl matni. HTTP/1.1 da header'lardan keyin bo'sh satr keladi.

**UZ** Agar 404 olsangiz, HTTP server javob bergan. Avval path to'g'ri yozilganini tekshiring. `Connection refused` bo'lsa, TCP ulanishi ochilmagan. Bu holatda hali HTTP javobi yo'q.

### Read a real response / HTTP response'ni terminalda o'qish

**EN** Run the first block in a terminal. Run the second in another terminal on the same machine. Stop the server with Ctrl+C.

**UZ** Birinchi blokdagi buyruqlar bilan fayl va server yarating. Serverni ochiq qoldiring. Shu kompyuterda ikkinchi terminalni ochib, curl buyruqlarini bajaring. Tugatgach, birinchi terminalda Ctrl+C bosing.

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

**UZ** Birinchi GET uchun 200 keladi. Body olti baytdan iborat: `salom` va yangi satr belgisi. HEAD shu faylning header'larini qaytaradi, faylning o'zini yubormaydi. Oxirgi GET mavjud bo'lmagan faylni so'raydi, shuning uchun 404 keladi. Status code'larni birinchi raqamidan ajrata olasiz: 1xx - oraliq xabar, 2xx - muvaffaqiyat, 3xx - boshqa manzilga o'tish yoki cache tekshiruvi, 4xx - so'rovdagi muammo, 5xx - serverdagi xato.

| Header / Header | English | O'zbekcha |
|---|---|---|
| Host | Selects the intended host on a shared HTTP/1.1 server. | Bir server bir nechta saytga xizmat qilsa, qaysi host uchun request kelganini bildiradi. |
| Content-Type | Identifies the media type and sometimes the character encoding. | Body ichida nima borligini bildiradi. Masalan, `text/html; charset=utf-8` - HTML matn, uni UTF-8 bilan o'qish kerak. |
| Content-Length | Counts bytes. For a compressed representation it counts the compressed bytes. | Body uzunligini baytlarda ko'rsatadi. Compression ishlatilsa, siqilgandan keyingi hajm olinadi. |
| Transfer-Encoding | With HTTP/1.1 chunked encoding the server can send pieces before it knows the total body size. A zero-size chunk marks the end of the data. | Server body hajmini oldindan bilmasa, HTTP/1.1 da uni bo'laklab (chunked) uzatishi mumkin. Har bir bo'lakdan oldin hajmi keladi. Hajm nol bo'lsa, ma'lumot tugagan. |
| Accept-Encoding / Content-Encoding | The client lists supported encodings. The server names the one used, such as gzip. | Client Accept-Encoding orqali qaysi encoding'larni qabul qilishini aytadi. Server Content-Encoding orqali qaysi birini ishlatganini bildiradi, masalan gzip. |

### Keep-alive and stateless requests / HTTP keep-alive va stateless request

**EN** Keep-alive lets a second HTTP/1.1 request reuse an open connection and skip a TCP handshake. The server still checks permissions for each protected request. Run the server below from the directory containing `hello.txt`, then run curl in another terminal. Look for the connection reuse message before the second GET. This exercise needs Python 3.11 or later.

**UZ** *Keep-alive* bir ulanishni keyingi so'rov uchun ham ochiq saqlaydi. Ikkinchi GET uchun yana TCP handshake kerak bo'lmaydi. *Stateless* esa har bir so'rovni tushunish uchun kerakli ma'lumot o'sha so'rov bilan kelishini bildiradi. Bir ulanishdan foydalanish client'ga qo'shimcha huquq bermaydi.

**UZ** Buni kuzatish uchun Python 3.11 yoki yangiroq versiyada quyidagi serverni `hello.txt` turgan katalogdan ishga tushiring. Boshqa terminalda curl buyrug'ini bajaring. Ikkinchi GET oldidan curl avvalgi ulanishni ishlatayotgani haqidagi satrni toping.

```sh
python3 -m http.server --protocol HTTP/1.1 --bind 127.0.0.1 8001
```

```sh
curl --noproxy '*' -v -o /dev/null http://127.0.0.1:8001/hello.txt -o /dev/null http://127.0.0.1:8001/hello.txt
```

**EN** For a packet-level view, capture your own exercise on the loopback interface in Wireshark. Apply the display filter `tcp.port == 8001`. Find the handshake, then the two GET requests on the same TCP stream. A separate `ping` measures ICMP reachability, while curl exercises the HTTP service.

**UZ** O'z kompyuteringiz ichidagi trafikni ko'rish uchun Wireshark'da *loopback interface*ni tanlang. Display filter maydoniga `tcp.port == 8001` yozing. Avval handshake'ni, keyin bir TCP oqimi ichidagi ikkita GET'ni toping. `ping` host ICMP echo xabariga javob berishini tekshiradi. HTTP xizmati ishlab turganini esa curl orqali ko'rasiz.

<a id="tls"></a>

## 7. TLS and HTTPS / TLS va HTTPS

**EN** For HTTPS over TCP, the browser opens a TCP connection and then starts the TLS handshake. The handshake establishes keys for protecting traffic. In a typical browser connection it also authenticates the server.

**EN** The server sends a certificate chain and proves it holds the matching private key. The browser checks the requested hostname against the certificate, checks validity dates and verifies a chain to a trusted authority. The private key stays on the server.

**EN** The peers derive symmetric traffic keys. For each direction, the sender encrypts and the receiver decrypts using the corresponding key. SSL was the predecessor of TLS.

**UZ** Brauzer HTTPS orqali TCP serverga ulansa, avval TCP handshake tugaydi. Keyin *TLS handshake* boshlanadi. Uning ikkita vazifasi bor: server kimligini tekshirish va keyingi xabarlarni himoyalash uchun kalitlar hosil qilish. Shundan so'ng brauzer HTTP so'rovini yuboradi.

**UZ** Server brauzerga *certificate* taqdim etadi. Unda qaysi sayt nomlari uchun qaysi ochiq kalit tasdiqlangani ko'rsatiladi. Brauzer sertifikatdagi nomni manzil satridagi nom bilan solishtiradi. Sertifikatning amal qilish muddatini ham tekshiradi. *Certificate chain* orqali sertifikatni o'zi ishonadigan markazgacha tekshirib chiqadi. Server raqamli imzo orqali mos *private key*, ya'ni maxfiy kalit o'zida ekanini isbotlaydi. Kalitning o'zi yuborilmaydi.

**UZ** Keyingi trafik uchun tomonlar *symmetric key* deb ataladigan kalitlarni hosil qiladi. Bir yo'nalishda yuboruvchi ma'lumotni shu kalit bilan shifrlaydi, qabul qiluvchi esa uni ochadi. SSL - TLS'dan oldin ishlatilgan protokol.

```sh
openssl s_client -connect example.com:443 -servername example.com -verify_hostname example.com -verify_return_error </dev/null
```

**EN** Server Name Indication (SNI) tells the server which hostname the client wants. This helps a server hosting several sites choose the appropriate certificate. In the output above, find the negotiated TLS version and the certificate verification result. This command performs the handshake without sending an HTTP request.

**UZ** *Server Name Indication* (SNI) orqali client qaysi saytni ochmoqchi ekanini handshake paytida aytadi. Bitta IP manzilda bir nechta sayt bo'lsa, bu nom serverga mos sertifikatni tanlashda yordam beradi. Yuqoridagi buyruq natijasidan TLS versiyasi va sertifikat tekshiruvi natijasini toping. Buyruqning o'zi HTTP so'rovini yubormaydi.

<a id="rest"></a>

## 8. REST APIs / REST API

**EN** Model resources with stable names such as `/books/27`. Each request carries the information needed to process it. GET reads a representation. POST to `/books` can create a book, returning 201 and its Location. PUT replaces the state at a known URL, PATCH describes an update, and DELETE removes the resource.

**UZ** Kitobni *resource* deb olaylik. Uning doimiy manzili `/books/27`. GET kitob haqidagi ma'lumotni oladi. Yangi kitob uchun client `/books` manziliga POST yuboradi. Server 201 qaytarib, yangi kitob manzilini `Location` header'ida ko'rsatishi mumkin. PUT shu manzildagi resursni to'liq almashtiradi. PATCH bir qismini yangilaydi. DELETE o'chiradi.

**EN** An operation is idempotent if repeating the same request has the same intended effect as making it once. Setting a book's title with PUT is one example. Creating a book with POST is different: if the server creates it but the reply is lost, a retry can create a duplicate unless the API recognizes the repeated request.

**EN** Offset pagination skips a set number of rows. An insertion before the offset can shift a page boundary. Cursor pagination resumes after a known item in a stable order. If two books have the same date, their IDs can break the tie. Compressing a large JSON response saves bytes at the cost of CPU time.

**UZ** Bir xil PUT'ni ikki marta yuborsangiz, kitob oxirida bir marta yuborgandagi holatda qoladi. Shu xususiyat *idempotency* deyiladi. POST bilan kitob yaratishda esa javobni kutish vaqti tugagani kitob yaratilmaganini anglatmaydi. Server takroriy so'rovni tanimasa, ikkinchi POST yana bitta kitob yaratishi mumkin.

**UZ** Katta ro'yxatni sahifalarga bo'lish *pagination* deyiladi. *Offset* nechta yozuvni tashlab o'tishni bildiradi. Oldinroqqa yangi yozuv qo'shilsa, sahifa chegarasi siljiydi. *Cursor* esa oxirgi o'qilgan yozuvdan davom etish uchun belgi beradi. Buning uchun yozuvlar barqaror tartibda turishi kerak. Masalan, sanalar teng kelsa, ikkinchi mezon sifatida kitob ID'sini ishlating. Katta JSON javobini siqish (compression) kamroq bayt uzatishga yordam beradi, lekin CPU vaqtini oladi.

### Benchmarking pagination / Pagination tezligini o'lchash

**EN** Compare page sizes of 20 and 100 by fetching the same 100 rows in each run. One needs five requests, the other just one. Measure time to the first page and time to the final row separately. Keep concurrency, connection reuse and cache state comparable. Report bytes transferred, failures and p95 latency: the time at or below which at least 95% of the measured responses completed.

**UZ** Bir sahifaga 20 ta yoki 100 ta kitob chiqarishni solishtiring. Har ikki safar bir xil 100 ta kitobni oling. Birinchi variantga beshta so'rov, ikkinchisiga bitta so'rov kerak. Birinchi sahifa ko'ringuncha va barcha yozuvlar kelguncha o'tgan vaqtni alohida yozing.

**UZ** Tajribalarda ma'lumotlar, parallel so'rovlar soni, cache holati va ulanishni qayta ishlatish shartlari bir xil bo'lsin. Bir necha marta o'lchang. Xatolar soni va baytlar hajmi bilan birga *p95 latency*ni ham yozing. Bu qiymat o'lchangan javob vaqtlarining kamida 95 foizi qaysi chegaradan oshmaganini ko'rsatadi.

<a id="browser"></a>

## 9. Building a simple browser / Oddiy brauzer yaratish

![Relative redirect followed by rendering / Nisbiy redirect va sahifani ko'rsatish](images/diagrams/browser-redirect.svg)

[Editable browser diagram / Brauzer chizmasini tahrirlash](images/diagrams/browser-redirect.excalidraw)

| Step / Qadam | English | O'zbekcha |
|---|---|---|
| 1. URL | Split a URL into its scheme, hostname, port, path and query. Send a slash for an empty path. Leave the fragment in the browser. | Pastdagi URL'da `https` - scheme, `example.com` - hostname, 8443 - port. `/books` - path, `id=27` - query. `#reviews` - fragment: brauzer uni serverga yubormaydi. Path bo'sh bo'lsa, `/` yuboriladi. |
| 2. Connection / 2. Connection | Resolve the host, connect to the port and establish TLS for HTTPS. Set a timeout. | DNS orqali host manzilini toping va portga TCP connection oching. HTTPS bo'lsa, TLS handshake bajaring. Timeout belgilang. |
| 3. Request / 3. Request | Send the request line and Host header, including a non-default port when applicable. | Birinchi satr (*request line*) method, path va HTTP versiyasini ko'rsatadi. Keyingi satrda Host header'ini yuboring. Port standart qiymatdan farq qilsa, Host ichida portni ham ko'rsating. |
| 4. Response / 4. Response | A single socket read may contain only part of a header or body. Read the framed message, bound its size and decode text using its charset. | Socket'dan bir marta o'qish butun response kelganini anglatmaydi. Header va body'ni HTTP framing bo'yicha o'qing. Hajmni cheklang va matnni charset bo'yicha oching. |
| 5. Navigation / 5. Navigation | Resolve Location and clicked links against the current page URL. Limit redirects. Pass the final URL to the HTML renderer as the base. | Location yoki link nisbiy bo'lsa, uni joriy URL bilan birlashtiring. Redirect soniga limit qo'ying. Oxirgi URL'ni HTML renderer'ga base URL sifatida bering. |
| 6. GUI | Fetch in a worker, deliver the result through a queue and update the page on the UI thread. Ignore an old response when a newer navigation has started. | Request'ni worker thread'da bajaring. Natijani queue orqali UI thread'ga uzating. Foydalanuvchi boshqa sahifaga o'tgan bo'lsa, eski response'ni ko'rsatmang. |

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
| HTTP/1.1 | A browser can reuse a TCP connection or open several in parallel. HTTP/1.1 pipelining sends several requests before the replies arrive. On that connection the replies must stay in request order. | Bir TCP ulanishidan qayta foydalanish yoki bir nechtasini parallel ochish mumkin. *Pipelining* bilan client javobni kutmasdan keyingi so'rovni yuboradi. Shu ulanishda javoblar so'rovlar tartibida kelishi kerak. |
| HTTP/2 | Frames from several streams share one TCP connection. A lost TCP segment can delay delivery of frames from any stream behind that gap. | Bir nechta HTTP stream bitta TCP connection orqali o'tadi. TCP segment yo'qolsa, undan keyin kelgan baytlar boshqa stream'ga tegishli bo'lsa ham kutadi. |
| HTTP/3 | HTTP uses QUIC streams over UDP with TLS 1.3. Loss on one stream can be repaired while another stream delivers available data. Streams still share congestion limits. | HTTP/3 UDP ustidagi QUIC stream'laridan va TLS 1.3 dan foydalanadi. Bitta stream yo'qolgan data'ni kutayotganida boshqasi tayyor data'ni yetkaza oladi. Congestion limit esa ular uchun umumiy. |

**EN** When a phone moves from Wi-Fi to mobile data, its IP and port can change. QUIC connection IDs let endpoints recognize the connection on the new path. The new path must be validated for migration to succeed.

**UZ** Telefon Wi-Fi'dan mobil internetga o'tganda IP manzil va port o'zgarishi mumkin. *Connection ID* - QUIC avvalgi ulanishni tanib olishi uchun ishlatadigan belgi. QUIC yangi yo'lni tekshirib, ulanishni o'sha yo'lda davom ettira oladi. Bu *connection migration* deyiladi.

<a id="security"></a>

## 11. Network security / Tarmoq xavfsizligi

**EN** Place controls where the relevant information is visible. A firewall can restrict source networks and ports. Network access control governs device admission, and a VPC separates network segments. A reverse proxy or WAF can inspect HTTP after TLS termination. The application still checks identity, permissions and input for every protected operation. An authenticated SSH tunnel can carry maintenance traffic to an internal service.

**UZ** *Firewall* trafikni IP manzil va port kabi belgilarga qarab o'tkazadi yoki to'sadi. *Network access control* (NAC) qurilmaning tarmoqqa kirish shartlarini tekshiradi. *Virtual private cloud* (VPC) xizmatlar uchun alohida virtual tarmoq beradi.

**UZ** *Reverse proxy* - client so'rovini qabul qilib, ichki serverga uzatadigan xizmat. TLS ulanishi proxy'da tugasa (TLS termination), u HTTP so'rovini o'qiy oladi. HTTP uchun mo'ljallangan filtr *web application firewall* (WAF) deyiladi. Ilova baribir kim murojaat qilganini va u nima qilishga haqli ekanini tekshiradi. Ichki xizmatga texnik xizmat ko'rsatishda *SSH tunnel*, ya'ni SSH ichidan o'tadigan himoyalangan ulanish ishlatilishi mumkin.

| Observation / Kuzatuv | Defensive interpretation / Himoya nuqtayi nazari |
|---|---|
| Unexpected certificate or HTTP downgrade / Kutilmagan certificate yoki HTTPS'dan HTTP'ga o'tish | Check the requested name, trust chain and HTTPS policy. HSTS helps browsers enforce HTTPS. / So'ralgan hostname, certificate chain va HTTPS sozlamalarini tekshiring. HSTS - brauzer shu domenga keyingi safar ham HTTPS orqali ulanishini talab qiladigan qoida. |
| Unexpected ARP or DNS mapping / ARP yoki DNS mosligi kutilganidan farq qiladi | Compare against known gateway and authoritative DNS data. Investigate configuration changes and possible spoofing. / Natijani gateway'ning ma'lum manzili va authoritative DNS server'dagi record bilan solishtiring. Sabab konfiguratsiya o'zgarishi yoki spoofing bo'lishi mumkin. |
| Large SYN backlog, UDP volume or many slow connections / SYN backlog, UDP traffic yoki sekin connection'lar ko'payishi | Compare traffic with normal demand. Apply connection deadlines, capacity limits and upstream filtering as appropriate. Distributed floods may involve botnets. / Trafikni odatdagi yuk bilan solishtiring. Holatga qarab connection timeout, resurs limitlari va upstream filtering qo'llanadi. Taqsimlangan trafik manbalaridan biri botnet bo'lishi mumkin. |

<a id="backend"></a>

## 12. Backend infrastructure / Backend infratuzilmasi

**EN** Follow `GET /books/27`. A reverse proxy accepts the public connection, terminates TLS and routes the request to a healthy backend. A forward proxy acts on behalf of an outgoing client. Load balancers can use round robin for similar instances, weights for unequal capacity or least connections for uneven workloads.

**UZ** `GET /books/27` avval reverse proxy'ga keladi. U so'rovni ichki serverga uzatadi. Proxy so'rov yuboradigan shu server *upstream* deyiladi. *Forward proxy* esa client nomidan tashqi xizmatga murojaat qiladi.

**UZ** Bir nechta serverdan birini tanlash vazifasini *load balancer* bajaradi. Round robin ularni navbat bilan tanlaydi. Weighted round robin quvvati kattaroq serverga ko'proq navbat beradi. Least connections esa ayni paytda faol ulanishlari eng kam serverni tanlaydi.

![Layer 7 routing by request path / Request path bo'yicha routing](images/diagrams/layer7-routing.png)

| Decision / Qaror | English | O'zbekcha |
|---|---|---|
| Cache / Cache | Look up book 27 in Redis. On a miss, read the database and cache the result with an expiry. After an update, invalidate or refresh the key to limit stale reads. | 27-kitobni avval Redis'dan qidiring. Cache ichida kitob topilmasa (*cache miss*), uni bazadan oling va TTL bilan cache'ga yozing. Kitob yangilanganda eski javob qaytmasligi uchun cache key'ni o'chiring yoki yangilang. |
| Rate limit / Rate limit | Bound requests per client in a time window. A token bucket allows a limited burst. HTTP 429 can tell the client to slow down. | Har bir client uchun ma'lum vaqt ichida nechta request o'tishini belgilang. Token bucket usulida oldindan yig'ilgan tokenlar birdaniga bir nechta so'rovni o'tkazishga imkon beradi. Limitga yetgan client 429 olishi mumkin. |
| Circuit breaker / Circuit breaker | A circuit breaker temporarily stops calls to a failing service. In the open state, calls fail quickly. A successful half-open trial closes the circuit so calls can resume. | *Circuit breaker* ketma-ket xato berayotgan xizmatga murojaatni vaqtincha to'xtatadi. Open holatida so'rov darrov rad etiladi. Half-open holatida sinov so'rovi o'tadi. Sinov muvaffaqiyatli bo'lsa, closed holatida odatdagi ish davom etadi. |
| Minimal HTTP server | Accept a TCP connection, parse the request line and headers within size limits, read the framed body, dispatch the method and write a complete response. | Ulanishni qabul qiling. Birinchi satr va header'larni o'qishda hajmni cheklang. Body tugaganini HTTP qoidalari bo'yicha aniqlang. So'ng so'rovni bajaradigan funksiyani (*handler*) chaqirib, javob yozing. |

### Following a request through a proxy / So'rovni proxy orqali kuzatish

**EN** An L4 balancer selects a backend for a transport connection. An L7 HTTP proxy can select a backend for each request using the host or path. For example, route `/images/` to a cache and `/orders/` to an application. A small reverse proxy first checks the request against policy, selects a healthy upstream, forwards the request with a deadline, then streams the response back. A timeout at the upstream and a local rate-limit rejection are different events in the logs. [Go proxy example](labs/go-proxy/proxy.go)

**UZ** L4 (transport qatlami) load balancer har bir TCP ulanishi uchun ichki server tanlaydi. L7 (ilova qatlami) proxy esa HTTP path va header'larni ham o'qiy oladi. Masalan, `/images/` uchun rasmni cache'dan berishi, `/orders/` uchun so'rovni buyurtmalar xizmatiga yuborishi mumkin.

**UZ** So'rov sekinlashsa, avval proxy log'ini o'qing. Ichki server javobi kechikdimi yoki proxy so'rovni ichkariga yuborishdan oldin to'xtatdimi? Bular ikki xil holat. [Go proxy kodi](labs/go-proxy/proxy.go)

### Sharing capacity fairly / Rate limit va token bucket

**EN** A single busy tenant can consume a shared quota. With a token bucket per tenant, capacity 10 and refill 2/s, an idle tenant can send ten requests immediately, then regain one token every half second. A leaky-bucket queue instead releases work at a steady rate and rejects arrivals when full. If three proxy instances share a quota in Redis, refill, check and debit must be atomic. Otherwise two instances can both spend the same last token.

**UZ** *Token bucket* usulida har bir so'rov bitta token sarflaydi. Har bir client uchun sig'im 10 ta token, to'lish tezligi esa soniyasiga 2 ta bo'lsin. To'la bucket bilan 10 ta so'rov darhol o'tadi. Keyin har yarim soniyada bitta yangi token paydo bo'ladi. *Leaky bucket* navbatga tushgan so'rovlarni bir maromda chiqaradi. Joy qolmasa, yangi so'rov rad etiladi.

**UZ** Uchta proxy umumiy limitni Redis'da saqlasa, tokenni tekshirish va yechishni bir butun amal sifatida bajarishi kerak. Bu *atomic operation* deyiladi. Aks holda ikkita proxy oxirgi tokenni bir vaqtda sarflashi mumkin.

<a id="journey"></a>

## 13. From the user to the server / Foydalanuvchidan servergacha

**EN** Consider a fresh HTTPS visit to `/books/27` over HTTP/1.1, with an edge proxy and no cached page. Each row identifies the next decision and the evidence available at that boundary.

**UZ** Brauzer `/books/27` sahifasini birinchi marta ochyapti. Sahifa cache'da yo'q. So'rovni tashqi tarmoqdan birinchi bo'lib *edge proxy* qabul qiladi. Jadval orqali so'rov qayerga borishini va javobdagi HTML qachon ekranga chiqishini kuzating.

| Stage / Bosqich | English | O'zbekcha |
|---|---|---|
| URL and DNS / URL va DNS | The browser splits host, path and query. The resolver supplies candidate addresses. Check DNS records and TTL when the wrong address appears. | Brauzer URL'dan host, path va query'ni ajratadi. Resolver mumkin bo'lgan IP manzillarini qaytaradi. Manzil noto'g'ri ko'rinsa, DNS record va TTL'ni tekshiring. |
| Route and link / Route va link | The host picks a route by destination prefix, typically the most specific match. On Ethernet it finds the next hop's link address using ARP for IPv4 or Neighbor Discovery for IPv6. Routers select the next hop again. | Host routing table'dan destination IP'ga mos eng aniq prefix'ni tanlaydi. Ethernet'da keyingi hop'ning MAC manzili IPv4 uchun ARP, IPv6 uchun Neighbor Discovery orqali topiladi. Har bir router keyingi hop'ni o'zi tanlaydi. |
| TCP and TLS / TCP va TLS | A client port and server port identify the endpoints. TCP establishes the stream. TLS verifies the service identity and negotiates keys. A reused connection can skip this setup. | TCP client bilan server orasida stream ochadi. TLS handshake paytida client server nomini tekshiradi va tomonlar key'larni kelishib oladi. Avvalgi connection ishlatilsa, bu jarayon takrorlanmasligi mumkin. |
| Edge and app / Edge proxy va ilova | The proxy picks an internal server and sets a deadline. The application identifies the caller, checks permission to read the book, then looks in the cache or database. Pass the same request ID along the path. | Proxy ichki serverni tanlaydi va javobni qachongacha kutishini belgilaydi. Ilova kim kitobni so'ragani va uni o'qishga haqli ekanini tekshiradi. Keyin ma'lumotni cache yoki bazadan oladi. Barcha xizmatlarga bir xil request ID bering. Shunda so'rov yo'lini ularning log'laridan topish mumkin. |
| Return and render / Response va rendering | The status and first response bytes reach the browser before the last byte. Parsing HTML can trigger more requests for CSS, scripts and images. The Network waterfall separates these from the original document. | Brauzer status va birinchi baytlarni response to'liq kelmasidan olishi mumkin. HTML parser CSS, script yoki rasmga duch kelganda yangi request boshlanadi. DevTools'dagi Network waterfall orqali ularni alohida ko'rasiz. |

### Tools by question / Savolga qarab vosita tanlash

| Tool and example / Vosita va buyruq | Read the result / Natijani o'qish |
|---|---|
| `ip route get 192.0.2.1`, `ip neigh` | Linux route, interface and cached neighbor entries / Linux tanlagan route, interface va neighbor cache'ni ko'rish |
| `dig example.com AAAA`, `getent ahosts example.com` | Compare a DNS query with the OS name-service view / DNS query natijasini operatsion tizimning hostname lookup natijasi bilan solishtirish |
| `ping -c 3 127.0.0.1`, `traceroute example.com` | Echo RTT and responding hops. Missing replies can reflect filtering / Ping orqali RTT'ni, traceroute orqali javob bergan hop'larni ko'rish. Ayrim hop'lar javobni filtrlashi mumkin. |
| `ss -ltn`, `nc -vz 127.0.0.1 9001` | Is the port listening, and can a TCP connection open? / Portda listening socket bormi? Shu portga TCP connection ochiladimi? |
| `curl -v http://127.0.0.1:8080/hello` | Inspect the method, host, status and headers before looking at timings / HTTP method, host, status va header'larni ko'rish |
| Wireshark, `tcp.port == 9001` | Filter local lab traffic and inspect the handshake and data direction / Loopback trafikidan TCP handshake'ni topish va data qaysi tomonga ketishini ko'rish |

```sh
curl -sS -o /dev/null -w 'dns=%{time_namelookup} tcp=%{time_connect} tls=%{time_appconnect} first=%{time_starttransfer} total=%{time_total}\n' https://example.com/
```

**EN** These are cumulative seconds from curl's start. On a fresh direct connection, subtract TCP time from TLS time to estimate the TLS phase. Time to first byte also includes transit and upstream work. Use service logs or traces to separate application and database time.

**UZ** curl barcha vaqtlarni bitta nuqtadan, ya'ni ishga tushgan paytdan boshlab sanaydi. Masalan, yangi bevosita ulanishda `time_appconnect - time_connect` taxminan TLS handshake vaqtini beradi. *Time to first byte* (TTFB) - javobning birinchi bayti kelguncha o'tgan vaqt. Unga yo'ldagi kechikish ham, server ishi ham kiradi. Database uchun qancha vaqt ketganini bilish uchun shu so'rovning log'ini yoki *trace*'ini, ya'ni qaysi bosqichda qancha vaqt o'tganini ko'rsatuvchi yozuvni ko'ring.

<a id="build"></a>

## 14. Build a server and proxy / Server va proxy qurish

**EN** Run an origin server in one terminal and a reverse proxy in another. The origin produces the response. The proxy receives the client's request on port 8080 and contacts the origin on port 9001. From the repository root, choose one origin and one proxy below. You can mix languages. Both origins accept GET requests and close the connection after each response.

**UZ** Ikki terminal oching. Birida asl javobni tayyorlaydigan server (*origin server*), ikkinchisida reverse proxy ishlaydi. Client 8080-portdagi proxy'ga ulanadi. Proxy ichki serverga 9001-port orqali murojaat qiladi. Repo ildizidan jadvaldagi bittadan server va proxy'ni ishga tushiring. Masalan, Python proxy'ni Go server bilan sinang. Ikkala server ham GET so'roviga javob bergach ulanishni yopadi.

| Component / Qism | Run / Ishga tushirish | Design / Tuzilishi |
|---|---|---|
| [Python origin](labs/request-path/origin.py) | `python3 labs/request-path/origin.py` | Read bounded lines, find the blank line, route and serialize the response / Birinchi satr va header'larni o'qishda hajmni cheklaydi. So'ralgan path bo'yicha javobni tanlab, baytlarini yozadi. |
| [Go origin](labs/request-path/origin.go) | `go run labs/request-path/origin.go` | TCP accept loop, one goroutine per connection, standard HTTP parser and explicit response framing / Server ulanishlarni ketma-ket qabul qiladi. Har biri uchun goroutine (Go alohida bajara oladigan vazifa) ochadi. HTTP parser so'rov qismlarini ajratadi. So'ng kod status, header va body'ni yozadi. |
| [Python reverse proxy](labs/request-path/proxy.py) | `python3 labs/request-path/proxy.py` | A fixed upstream, GET path and query forwarding, a 64 KiB text response limit / Bitta upstream'ga GET path va query'ni uzatadi. Matnli response uchun limit 64 KiB. |
| [Go reverse proxy](labs/go-proxy/proxy.go) | `(cd labs/go-proxy && UPSTREAMS=http://127.0.0.1:9001 go run .)` | Middleware, round robin for multiple configured upstreams, streaming responses / Asosiy handler'dan oldin ishlaydigan kod (middleware) so'rovni tekshiradi. Proxy ichki serverlarni navbat bilan tanlaydi va javobni kelgan sari uzatadi. |

```sh
curl -i http://127.0.0.1:9001/hello
curl -i 'http://127.0.0.1:8080/hello?lang=uz'
curl -i http://127.0.0.1:8080/missing
```

**EN** The first two requests return 200 and six body bytes (`salom` plus a newline). The third returns 404. Stop the origin and repeat the second request. The proxy now returns 502 because it cannot connect to the origin. The Go proxy also limits each client IP to five requests per 60-second window by default. A 429 means that limit was reached.

**UZ** Birinchi ikki GET uchun bir xil natija keladi: status 200 va olti bayt, ya'ni `salom` hamda yangi satr. Uchinchi GET uchun server 404 qaytaradi. Endi faqat ichki serverni to'xtating. Ikkinchi GET'ni qayta yuboring. Proxy ichki serverga ulana olmagani uchun `502 Bad Gateway` qaytaradi. Go misolida har bir client IP uchun 60 soniyada beshta so'rovga ruxsat bor. 429 kelsa, shu limitga yetgansiz.

<a id="realtime"></a>

## 15. Real-time systems / Real vaqt tizimlari

| Topic / Mavzu | English | O'zbekcha |
|---|---|---|
| WebSocket | In a chat, either endpoint can send a message on an open WebSocket. Give messages IDs. On reconnect, the client can request messages after the last ID it saw. Bound the send queue for slow readers. | Ochiq WebSocket orqali ikkala tomon ham xabar yubora oladi. Xabarga ID bersangiz, client qayta ulanganda oxirgi ko'rgan ID'dan keyingi xabarlarni so'ray oladi. Client xabarlarni sekin olsa, unga yuborishni kutayotgan xabarlar navbati (*send queue*) chegaradan oshmasin. |
| Service communication / Service-to-service communication | Checkout may need an immediate stock reservation via request and response. Sending the receipt can follow asynchronously. If a queue delivers the same order event twice, use its ID to prevent duplicate receipts. | Checkout buyurtmani tasdiqlashdan oldin stock service'dan javob kutishi mumkin. Chekni esa keyinroq event orqali yuborish mumkin. Bir xil event takror kelsa, event ID orqali takroriy chek yaratilishining oldi olinadi. |
| Tunneling / Tunneling | A tunnel carries an inner stream over an outer connection. In a managed service link, authenticate both endpoints, restrict permitted destinations and close both sides when the session ends. The outer connection and inner service can fail independently. | Tunnel ichki stream'ni tashqi connection orqali tashiydi. Xizmatlarni ulayotganda tunnelning ikki uchini tekshiring va qaysi manzillarga yo'l ochilishini belgilang. Tunnel ishlayotgan bo'lsa ham ichkaridagi service javob bermasligi mumkin. |

### WebSocket room / WebSocket orqali suhbat

**EN** A browser starts an HTTP/1.1 WebSocket handshake. If the server accepts the upgrade it returns 101. The connection then carries frames in both directions. A text message may span frames, and a socket read may end in the middle of a frame. The library handles framing, masking and ping/pong. Our server handles room membership and broadcasts. Open a listening client before sending a message from another terminal.

**UZ** *WebSocket* ochiq ulanish orqali har ikki tomonga xabar yuborish imkonini beradi. HTTP/1.1 bilan boshlaganda client boshqa protokolga o'tishni (*upgrade*) so'raydi. Server rozi bo'lsa, `101 Switching Protocols` qaytaradi. Endi server yangi xabarni client alohida so'ramasidan ham yubora oladi.

**UZ** Bitta xabar bir nechta WebSocket frame'ga bo'linishi mumkin. Uni yig'ish va ulanish ishlayotganini ping/pong orqali tekshirishni kutubxona bajaradi. Bizning kod esa chatga kim ulanganini saqlaydi va xabarni ularga tarqatadi. Avval ikkinchi terminalda tinglovchini oching. Keyin uchinchi terminaldan xabar yuboring.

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

**UZ** Ikkala terminalda ham `salom` chiqadi. Ulanish uzilgan paytda kelgan xabarlarni client olmaydi. Chat tarixini tiklash uchun xabarlarni tartib raqami bilan saqlang. Qayta ulangan client oxirgi olgan raqamini aytsa, server keyingi xabarlarni yubora oladi. Agar chat bir nechta serverda ishlasa, boshqa serverga ulanganlar ham xabarni olishi uchun serverlar orasida umumiy xabar oqimi kerak. [Chat server va client kodi](labs/request-path/chat.py)

### Service boundaries and replay / Microservice'lar HTTP orqali qanday gaplashadi?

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

**EN** Run stock and checkout in separate terminals. The client calls `/quote/27` on checkout. Checkout calls `/stock/27` on stock, waits for its response and returns a JSON quote. This is a synchronous call: checkout needs stock's answer to finish its own. Reading the stock count checks availability. Reserving an item would also require an atomic update. [Two-service HTTP example](labs/request-path/services.py)

**UZ** `checkout` va `stock` ikkita alohida xizmat. Client faqat checkout'dan `/quote/27` ni so'raydi. Checkout esa stock'ga `GET /stock/27` yuboradi. Mahsulot borligi haqidagi javob kelgach, checkout client'ga JSON qaytaradi. Bu *synchronous call*: bir xizmat javobini tugatishi uchun boshqasini kutadi. Misol mahsulot borligini tekshiradi. Uni band qilish uchun qoldiqni ham bir butun amal bilan yangilash kerak. [Ikkita service kodi](labs/request-path/services.py)

```sh
# Terminal 1
python3 labs/request-path/services.py stock
# Terminal 2
python3 labs/request-path/services.py checkout
# Terminal 3
curl -i http://127.0.0.1:9100/quote/27
# {"item": 27, "in_stock": true}
```

**EN** Find the response's `X-Request-ID` in both terminal logs. It connects the quote to the stock lookup that served it. Stop stock and repeat the request. A refused connection produces a 502. A connection that opens but times out waiting for stock produces a 504. An available stock service reporting zero units can return a successful response with `in_stock: false` in the quote.

**UZ** Javobdan `X-Request-ID` qiymatini oling va ikkala terminal log'idan qidiring. Bir xil ID shu ikkita yozuv bitta so'rovga tegishli ekanini ko'rsatadi. Stock'ni to'xtatib, yana urinib ko'ring. Checkout ulana olmasa, 502 qaytaradi. Stock ulanishni qabul qilib, vaqtida javob bermasa, 504 qaytadi. Bu xatolar «mahsulot qolmadi» degani emas. Qoldiq nol bo'lsa, checkout muvaffaqiyatli javob ichida `in_stock: false` qaytara oladi.

### Asynchronous delivery / Asynchronous delivery va outbox

**EN** Checkout needs a stock reservation before it confirms an order. Give that synchronous call a deadline within the caller's remaining time budget. If a reply is lost after reservation, reconcile using the same order ID. A receipt can arrive later. Commit the order and an outbox event together, then have a worker deliver the event. A crash between the receipt commit and the delivery acknowledgement can cause redelivery.

**UZ** Buyurtmani tasdiqlash uchun mahsulotni band qilish kerak. Bunga ajratilgan oxirgi vaqt (*deadline*) client kutishga tayyor bo'lgan vaqtdan oshmasin. Band qilish bajarilib, javobi yo'qolsa, qayta urinishdan oldin o'sha order ID bo'yicha holatni tekshiring.

**UZ** Chekni keyinroq yuborish mumkin. Buyurtma bilan birga «buyurtma yaratildi» degan xabarni (*event*) bitta transaction ichida saqlang. Shunda ikkala yozuv ham saqlanadi yoki ikkalasi ham bekor qilinadi. Yuborishni kutayotgan xabarlar jadvali *outbox* deyiladi. Alohida dastur, ya'ni *worker*, xabarni shu jadvaldan olib yetkazadi.

```sh
python3 labs/request-path/outbox.py
# delivery 1: 1 receipt(s) created
# delivery 2: 0 receipt(s) created
```

**EN** The demo uses two independent SQLite stores and simulates message delivery in one process. A unique event ID on the receiving side makes the second delivery harmless. To diagnose a delayed receipt, follow one order ID across the request log, pending outbox and receipt store. [Transaction and replay code](labs/request-path/outbox.py)

**UZ** Misolda buyurtmalar va cheklar alohida SQLite bazalarida turadi. Birinchi urinishda chek yaratiladi. Lekin xabar qabul qilingani haqida tasdiq (ACK) kelmagandek qilinadi. Worker o'sha event'ni yana yuboradi. Cheklar jadvalida event ID uchun *unique constraint* bor: bir xil ID bilan ikkinchi yozuv qo'shib bo'lmaydi. Shu sababli ikkita urinishdan bitta chek chiqadi. [Outbox va retry kodi](labs/request-path/outbox.py)

### Build a local tunnel / Lokal tunnelni noldan qurish

```text
curl -> TCP 127.0.0.1:9081 -> [length | bytes] -> Unix socket
                                                       |
       HTTP origin 127.0.0.1:9001 <- decoded TCP bytes <-+
```

**EN** Start either origin from section 14. The tunnel inlet takes bytes from the client and sends frames through a private Unix socket. The outlet reads the two-byte big-endian length, reads exactly that many bytes and forwards them to the fixed origin. Replies take the same path in reverse. A zero-length frame closes the sending half so that a client can finish writing and still read a reply. This local Unix exercise uses Python 3.11+ and a 15-second session deadline.

**UZ** 14-bo'limdagi serverlardan birini ishga tushiring. Tunnel'ning kirish tomoni ma'lumotni bloklarga ajratadi. Har bir blok oldiga uning uzunligini ikki baytda yozadi. Tayyor frame shu mashinada ikkita ulanish uchini bog'laydigan *Unix socket* orqali ketadi.

**UZ** Chiqish tomoni avval uzunlikni o'qiydi. U *big-endian* tartibida yozilgan, ya'ni sonning yuqori tartibli bayti birinchi keladi. Masalan, 256 uzunlik ikki baytda `01 00` ko'rinishida uzatiladi. Chiqish tomoni aynan ko'rsatilgan miqdorda bayt olib, ichki serverga beradi. Nol uzunlik shu tomondan yuborish tugaganini bildiradi. Teskari yo'nalish ochiq qoladi, shuning uchun client hali javobni o'qiy oladi. Mashq uchun Python 3.11 yoki yangirog'i kerak. Har bir ulanishga 15 soniya beriladi.

```sh
python3 labs/request-path/tunnel.py
# Another terminal / Boshqa terminal
curl -i http://127.0.0.1:9081/hello
```

**EN** The expected response is 200 with the body `salom`. The tunnel forwards bytes without interpreting the HTTP path. The reverse proxy in section 14 parses the request and can make routing decisions from it. [Tunnel encoder, decoder and relay](labs/request-path/tunnel.py)

**UZ** curl'da 200 va `salom` chiqadi. Tunnel HTTP path'ni o'qimaydi. Uning vazifasi - baytlarni boshqa tomonga yetkazish. 14-bo'limdagi reverse proxy esa HTTP so'rovini o'qiydi va path bo'yicha ichki server tanlay oladi. [Tunnel kodi](labs/request-path/tunnel.py)

<a id="wrk"></a>

## 16. Benchmark with wrk / wrk bilan yuklamani o'lchash

**EN** First verify one request against your local origin. A load test measures latency and throughput at a chosen load. Throughput here means completed requests per second. A stress test raises the load in steps. Record where latency rises, errors appear or throughput stops increasing. Stop at the resource or service limits set for the experiment.

**UZ** Avval lokal manzilga bitta so'rov yuborib, javobni tekshiring. Keyin kichik *load test* o'tkazing: bir nechta client murojaat qilganda javob qancha vaqt oladi? Server soniyasiga nechta so'rovni tugatadi? Ikkinchi ko'rsatkich *throughput* deyiladi. *Stress test* davomida yuklamani bosqichma-bosqich oshirasiz. Javoblar sekinlasha boshlagan yoki throughput o'smay qolgan nuqtani yozing. Tajriba uchun tanlangan chegarada to'xtang.

```sh
# Section 14 local origin / 14-bo'limdagi lokal server
curl -i http://127.0.0.1:9001/hello
wrk -t1 -c2 -d1s http://127.0.0.1:9001/hello
wrk -t1 -c4 -d5s --latency http://127.0.0.1:9001/hello
```

**EN** In the recorded Express.js and Go comparison, each server ran separately at the same local address. The recorded command was:

**UZ** Quyidagi o'lchovda Express.js va Go serverlari bir xil lokal manzilda navbat bilan ishlagan. Ikkalasiga ham shu buyruq bilan so'rov yuborilgan.

```sh
wrk -t4 -c400 -d30 http://localhost:8080
```

| Flag / Parametr | English | O'zbekcha |
|---|---|---|
| `-t4` | Four client-side load-generator threads. | Load generator to'rtta thread ishlatadi. |
| `-c400` | 400 total concurrent connections shared across those threads. | 400 ta parallel connection barcha thread'lar orasida taqsimlanadi. |
| `-d30` | Target run duration of 30 seconds. Use the printed elapsed time for rates. | Test 30 soniyaga mo'ljallangan. Hisoblashda wrk chiqargan haqiqiy elapsed time'ni oling. |
| `--latency` | Add percentile detail in a new run. | Natijaga latency percentile'larini qo'shadi. |

![Original terminal output for the local Express.js and Go runs / Express.js va Go lokal sinovlarining terminal natijasi](images/diagrams/express-go-wrk.png)

| Observed metric / O'lchov | Express.js | Go |
|---|---:|---:|
| Completed requests / Tugallangan so'rovlar | 248,050 | 5,586,256 |
| Elapsed / O'tgan vaqt | 30.04 s | 30.10 s |
| Requests per second / Soniyadagi so'rovlar | 8,257.52 | 185,605.75 |
| Average latency / Average latency | 50.74 ms | 2.60 ms |
| Maximum observed latency / Maximum latency | 1.99 s | 42.20 ms |
| Reported timeouts / Qayd etilgan timeout | 214 | 0 |


**EN** In these runs the Go endpoint completed about 22.5 times as many requests per second. Read the overall `Requests/sec` line below the per-thread statistics. The transfer totals also differ.

**EN** Before attributing the gap to either runtime, compare response bytes, status codes, headers, connection reuse, worker counts, CPU use and versions. Both runtimes have garbage collection. Profiling can show where time is spent. The screenshot does not include the original handlers or hardware configuration.

**UZ** Shu ikki sinovda Go server soniyasiga taxminan 22.5 baravar ko'p so'rovni tugatgan. Umumiy raqam terminaldagi `Requests/sec` qatorida. `Thread Stats` esa yuk yuborayotgan alohida thread'lar statistikasini ko'rsatadi.

**UZ** Rasmda uzatilgan jami baytlar ham farq qiladi. Natija sababini bilish uchun javob hajmi, header'lar, keep-alive, worker soni, CPU sarfi va versiyalarni solishtirish lozim. Kutishni yoki CPU vaqtini qaysi funksiya olayotganini o'lchash *profiling* deyiladi. Asl handler kodi va sinov mashinasining sozlamalari berilmagan. Shu raqamlarning o'zi farqni dasturlash tiliga bog'lash uchun yetarli emas.

**EN** To compare your own implementations, use the same endpoint, response bytes and connection policy. Warm up each server, alternate their run order and repeat each configuration. Keep successful statuses, timeout and other errors alongside RPS and p95/p99. The teaching origins in section 14 close each response, so their timings include fresh connections. Running the load generator on the same host also shares CPU capacity with the server.

**UZ** Ikkala serverga bir xil so'rov yuboring. Javob hajmi va ulanishni qayta ishlatish shartlari ham bir xil bo'lsin. O'lchashdan avval ikkala serverga bir oz so'rov yuboring (*warm-up*). Keyin sinov tartibini almashtirib, har birini bir necha marta takrorlang.

**UZ** Hisobotda soniyasiga tugallangan so'rovlar (RPS), p95 va p99 latency hamda xatolar soni birga tursin. 14-bo'lim serverlari javobdan keyin ulanishni yopadi. Demak, navbatdagi ulanishni ochish vaqti ham natijaga kiradi. So'rov yuboruvchi dastur va server bitta kompyuterda ishlasa, ikkovi bir CPU resursidan foydalanishini ham hisobga oling.

## Reading and illustration credits / Manbalar

- [TCP](https://www.rfc-editor.org/rfc/rfc9293), [DNS](https://www.rfc-editor.org/rfc/rfc1034), [HTTP](https://www.rfc-editor.org/rfc/rfc9110), [TLS](https://www.rfc-editor.org/rfc/rfc8446), [QUIC](https://www.rfc-editor.org/rfc/rfc9000), [WebSocket](https://www.rfc-editor.org/rfc/rfc6455).
- Layer 7 routing illustration / Layer 7 marshrutlash rasmi: [ByteByteGo](https://blog.bytebytego.com/p/how-databricks-implemented-intelligent).
- Client-server and P2P illustration from the author's study notes / Client-server va P2P rasmi muallifning o'quv qaydlaridan olindi.
