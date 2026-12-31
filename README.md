# Networking notes / Networking bo'yicha qaydlar

Abdukarim Qarshiyev

**EN** Follow a page request from a Linux process to a backend service. Each lesson pairs an English explanation with its Uzbek counterpart. Both use the same packets, commands and diagrams.

**UZ** Brauzerda sahifa ochsangiz, request qayerga boradi va serverdan javob qanday keladi? Buni Linux'dagi socket'dan boshlab, backend service'gacha kuzatamiz. Buyruqlarni o'zingiz ishga tushirib, har bir bosqichda nima bo'lganini ko'rishingiz mumkin.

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

**EN** A process refers to open files, pipes and sockets by small integers called file descriptors. In a typical shell, 0 is standard input, 1 is output and 2 is error output. A pipe connects one process's output to another's input. A TCP server keeps a listening socket open. Each successful `accept()` returns a separate descriptor for one connection. A descriptor leak can prevent new connections even when the machine still has memory.

**UZ** Linux har bir ochiq fayl, pipe yoki socket uchun process'ga bitta raqam beradi. Bu raqam *file descriptor* (FD) deyiladi. Shell'da odatda 0 - stdin, 1 - stdout, 2 - stderr. Pipe bir process'ning stdout'ini boshqasining stdin'iga ulaydi. TCP server yangi connection kutish uchun listening socket ochadi. Har bir muvaffaqiyatli `accept()` shu client bilan gaplashish uchun alohida FD qaytaradi. Server ishlatib bo'lgan FD'larni yopmasa, limitga yetib, yangi connection qabul qilolmay qoladi.

| Command / Buyruq | What to look for / Nimaga qarash kerak |
|---|---|
| `pwd`, `ls -l`, `cd` | Working directory, file permissions and navigation / Lokal katalog, fayl ruxsatlari va kataloglar orasida o'tish |
| `less app.log`, `rg 'timeout' app.log` | Read a log and locate matching lines / Log faylini o'qish va kerakli satrni topish |
| `ss -ltn` | Listening TCP sockets with numeric ports / Qaysi TCP socket qaysi portda connection kutayotganini ko'rish |
| `ls /proc/$$/fd`, `ulimit -n` | Shell descriptors and the current soft limit / Shell ochgan file descriptor'lar va ular soni uchun soft limit |
| `ps -p $$`, `tmux ls` | Current shell process and saved terminal sessions / Shell process'i va mavjud tmux session'lar |

<a id="models"></a>

## 2. Network models and addressing / Client-server, P2P va IP manzillar

![Client-server and peer-to-peer topologies / Client-server va P2P topologiyalari](images/diagrams/client-server-peers.png)

**EN** In the left picture each device receives data from the server. On the right, peers can forward parts they already hold. A peer may therefore act as both client and server. A hybrid design can use a central directory to find peers while leaving data transfer to the peers.

**UZ** Chapdagi rasmda barcha qurilmalar faylni bitta serverdan oladi. O'ngdagi peer-to-peer (P2P) modelida esa faylning bir qismini olgan peer shu qismni boshqalarga ham yubora oladi. Ikkala usulni birga ishlatish mumkin: server peer'larni topishga yordam beradi, faylning o'zi esa ular orasida bevosita uzatiladi.

### One packet, several addresses / Frame va packet ichidagi manzillar

**EN** In OSI terms, bits travel over the physical medium, a link frame reaches the next hop, an IP packet identifies the destination and a transport header identifies the port. Presentation, session and application functions sit above transport. On Ethernet, ARP resolves the next hop's IPv4 address to a MAC address. For an off-subnet destination that is normally the gateway's MAC. DHCP can lease an IP address, prefix, gateway and DNS settings. Static configuration supplies them directly.

**UZ** Ethernet orqali HTTP request yuborilganda har bir layer boshqa savolga javob beradi. Ethernet frame keyingi hop'ning MAC manziliga boradi. IP packet'da oxirgi host'ning IP manzili bor. TCP header'dagi port esa host ichidagi xizmatni tanlashga yordam beradi. IPv4 tarmog'ida keyingi hop'ning MAC manzilini ARP orqali topamiz. Masalan, server boshqa subnet'da bo'lsa, birinchi frame gateway'ga yuboriladi. Host IP manzil, prefix, gateway va DNS sozlamalarini DHCP orqali olishi yoki qo'lda sozlashi mumkin.

```text
Client                 NAT/PAT gateway          Server
192.168.1.8:52101  ->  203.0.113.7:61001  ->  198.51.100.4:443
```

**EN** The OS selects an ephemeral source port. TCP distinguishes connections by the two IP addresses and two ports. PAT records the translation so replies reach the same client. Port forwarding adds a configured mapping for incoming traffic, for example public port 8443 to an internal service on 443.

**UZ** Misolda client vaqtinchalik port (`ephemeral port`) sifatida 52101 ni olgan. TCP har bir connection'ni to'rtta qiymat orqali taniydi: source IP, source port, destination IP va destination port. PAT gateway ichki manzil va portni tashqi manzil va portga almashtiradi. Javob kelganda uni qaysi client'ga berishni o'z jadvalidan topadi. Port forwarding'da esa moslikni oldindan beramiz: masalan, tashqaridan 8443-portga kelgan connection ichki serverning 443-portiga boradi.

### Choose the next hop / Next hop qanday tanlanadi?

**EN** A host at `192.0.2.18/27` has 27 network bits and five host bits. Its subnet covers .0 through .31 (.0 is the network address and .31 is the IPv4 broadcast). To reach .28 it resolves the peer on the link. To reach .34 it consults the routing table and, for a default route via .1, resolves .1 instead. The IP destination remains .34. An Ethernet switch forwards frames inside a VLAN using MAC addresses. A router forwards packets between subnets using prefixes.

**UZ** `192.0.2.18/27` uchun birinchi 27 bit subnet'ni, qolgan 5 bit esa shu subnet ichidagi manzilni belgilaydi. Diapazon .0 dan .31 gacha: .0 - network address, .31 - broadcast address. .28 shu subnet'da, shuning uchun host ARP orqali bevosita .28 ning MAC manzilini topadi. .34 boshqa subnet'da. Agar routing table keyingi hop sifatida .1 ni ko'rsatsa, frame .1 ning MAC manziliga ketadi, lekin IP packet'da destination .34 bo'lib qoladi. Switch VLAN ichida MAC manzilga qarab, router esa subnetlar orasida IP prefix'ga qarab yo'l tanlaydi.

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

**EN** TCP presents an ordered byte stream. In the diagram, SYN consumes one sequence number. Three bytes starting at 101 occupy positions 101-103. ACK 104 means the receiver expects byte 104 next. With five bytes the ACK would be 106. Each direction has its own sequence space. FIN closes one direction cleanly while RST aborts the connection.

**UZ** TCP ilovaga baytlarni yuborilgan tartibda beradi. Chizmada SYN bitta sequence number egallaydi. Keyingi uch baytning raqamlari 101, 102 va 103. Qabul qiluvchi `ACK 104` yuborganda, «103 gacha oldim, endi 104 ni kutyapman» degan bo'ladi. Uchta o'rniga beshta bayt kelsa, ACK 106 bo'ladi. Har bir tomon o'z sequence number'larini yuritadi. FIN yuborish yo'nalishini yopadi, RST esa connection'ni uzadi.

| Concept / Tushuncha | English | O'zbekcha |
|---|---|---|
| Header and checksum / Header va checksum | The header carries ports, sequence and ACK numbers, flags, receive window and checksum. The checksum detects many accidental transmission errors. | TCP header'da portlar, sequence number, acknowledgment number, flag'lar, receive window va checksum bor. Checksum uzatishda buzilgan segmentni aniqlashga yordam beradi. |
| RTT and loss / RTT va packet loss | Round-trip time includes travel in both directions. ACK timing helps the sender estimate when to retransmit lost data. | Round-trip time (RTT) - ma'lumot jo'natilganidan uning ACK'i qaytguncha o'tgan vaqt. TCP qayta yuborish uchun timeout tanlashda RTT o'lchovlaridan foydalanadi. |
| MTU, MSS, PMTUD | A path with MTU 1500 allows 1460 TCP payload bytes with 20-byte IPv4 and TCP headers each. Options and tunnels can reduce the payload. Path MTU discovery finds a usable packet size along the route. | MTU 1500 bayt bo'lsin. IPv4 va TCP header'lari 20 baytdan olsa, bitta segmentga 1460 bayt payload sig'adi. Qo'shimcha header yoki tunnel bu hajmni kamaytiradi. Path MTU Discovery (PMTUD) butun yo'lga mos hajmni topishga yordam beradi. |
| Buffers and flow control / Buffer va flow control | The receive window limits outstanding data to what the receiver can buffer. A slow reader can advertise a zero window. | Qabul qiluvchi receive window orqali buffer'da qancha bo'sh joy borligini bildiradi. Ilova sekin o'qib, buffer to'lib qolsa, receive window nolga tushishi mumkin. |
| Congestion and slow start / Congestion control va slow start | The congestion window also limits outstanding data. Slow start grows it rapidly as ACKs arrive. Later growth and responses to loss depend on the congestion controller. | Congestion window yuborilgan, ammo hali ACK kelmagan ma'lumot hajmini cheklaydi. Slow start paytida ACK kelgani sari bu limit tez o'sadi. Keyingi o'zgarishlar congestion control algoritmiga bog'liq. |
| Head-of-line blocking / Head-of-line blocking | A gap delays delivery of later bytes on the same stream until the gap is filled. | TCP stream'da bir bayt yetishmasa, undan keyingi baytlar allaqachon kelgan bo'lsa ham ilova ularni kutadi. Bu head-of-line blocking deyiladi. |
| TCP Fast Open | When both ends support it, a returning client can include data in its SYN. Applications must account for possible replay of early data. | Ikkala tomon TCP Fast Open'ni qo'llasa, qayta ulanayotgan client SYN bilan birga data yuborishi mumkin. Ilova bu data takror kelishi mumkinligini hisobga olishi kerak. |

### Small writes and delayed ACKs / Nagle's algorithm va delayed ACK

**EN** Suppose a client writes a length prefix, then immediately writes a two-byte command. TCP can combine both writes into one segment or split them. While earlier bytes remain unacknowledged, Nagle's algorithm can hold a small write. The peer can also briefly delay an ACK while waiting for more data or an outgoing reply. If the peer needs the command before it can reply, the two waits can add visible latency. Try writing the complete command together. Compare latency and segment counts before choosing `TCP_NODELAY`.

**UZ** Client avval xabar uzunligini, keyin ikki baytli buyruqni yozdi deylik. Ikki marta yozish aynan ikkita TCP segment ketishini anglatmaydi. Nagle's algorithm oldingi baytlar uchun ACK kelguncha kichik yozuvni ushlab turishi mumkin. Qarshi tomon ham ACK'ni keyingi javob bilan birga yuborish uchun biroz kutishi mumkin. Bunga delayed ACK deyiladi. Agar javob buyruqning ikkinchi qismiga bog'liq bo'lsa, kutish cho'ziladi. Buyruqni yaxlit yozib ko'ring. Keyin `TCP_NODELAY` bilan va usiz latency hamda segmentlar sonini solishtiring.

### Listening backlog / Listening socket va accept queue

**EN** On Linux, established connections can wait in the listening socket's accept queue until the application accepts them. If this queue grows during a burst, compare the arrival rate with the application's accept rate. A larger backlog can absorb a short burst. Sustained growth calls for finding the bottleneck. Half-open handshakes are tracked separately.

**UZ** Linux'da TCP handshake tugashi bilan ilova connection'ni darrov qabul qilishi shart emas. U `accept()` chaqirilguncha accept queue'da kutishi mumkin. Bir paytda ko'p client kelganda kattaroq backlog qisqa yuklamani sig'diradi. Navbat doim o'sib borsa, server yangi connection'larni qanchalik tez qabul qilayotganini tekshiring. Handshake hali tugamagan connection'lar alohida hisoblanadi.

<a id="udp"></a>

## 4. UDP datagrams / UDP datagram qanday uzatiladi?

**EN** UDP preserves message boundaries. Two sends produce two datagrams. Each may arrive, arrive late, be duplicated or disappear independently. The UDP header has source and destination ports, length and checksum. An application that needs retries, ordering or congestion control must arrange them. DNS commonly uses UDP for small queries. QUIC adds reliable streams over UDP.

**UZ** UDP har bir xabarni alohida datagram sifatida uzatadi. Ikkita datagram yuborsangiz, biri kelib, ikkinchisi yo'qolishi yoki kechikishi mumkin. UDP header'da source port, destination port, length va checksum bor. Ilovaga retry, tartib yoki congestion control kerak bo'lsa, bularni UDP ustidagi protokol ta'minlaydi. Masalan, DNS kichik request uchun ko'pincha UDP ishlatadi, QUIC esa UDP ustida ishonchli stream yaratadi.

<a id="dns"></a>

## 5. DNS and caching / DNS va cache

![Resolver follows referrals / Resolver yo'llanmalar orqali javobni topadi](images/diagrams/dns-lookup.svg)

[Editable DNS diagram / DNS chizmasini tahrirlash](images/diagrams/dns-lookup.excalidraw)

**EN** A client asks a recursive resolver for a final answer. With an empty cache, the resolver can query a root server, follow its referral to the TLD server, then ask the domain's authoritative server. These iterative queries are made by the resolver. A cached delegation skips part of the journey. A cached answer can skip all three upstream queries.

**UZ** Client recursive resolver'dan domenning manzilini so'raydi. Cache bo'sh bo'lsa, resolver avval root server'dan tegishli TLD server'ni, keyin TLD server'dan domenning authoritative server'ini topadi. Yakuniy DNS record'ni authoritative server beradi. Bu bosqichma-bosqich so'rovlar iterative query deyiladi. Resolver qaysi serverga borishni cache'dan bilsa, yo'l qisqaradi. Yakuniy javob ham cache'da bo'lsa, u client'ga darhol qaytadi.

| Record / DNS record | English | O'zbekcha |
|---|---|---|
| A / AAAA | IPv4 / IPv6 address | A record IPv4 manzilini, AAAA record IPv6 manzilini beradi. |
| CNAME | Alias pointing to another name | Alias qaysi canonical name'ga tegishli ekanini bildiradi. |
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

**UZ** `dig` natijasida har bir qatorni chapdan o'ngga o'qing: name, qolgan TTL (soniyada), class, type va value. DNS record o'zgarganda ayrim resolver'larda eski javobning TTL'i hali tugamagan bo'lishi mumkin. Shuning uchun bir domen vaqtincha ikki xil javob beradi. Ikkinchi so'rovda TTL kamaygan bo'lsa, bu cache'dan javob kelganiga mos belgi. Ikkala TTL bir xil bo'lsa, faqat shu belgiga qarab xulosa qilib bo'lmaydi.

<a id="http"></a>

## 6. HTTP requests and responses / HTTP request va response

**EN** The client selects a method and a request target. The server returns a status, headers and, when allowed, a body. HTTP/1.1 separates the header block from the body with a blank line. A 404 tells you an HTTP server answered, so troubleshooting can start with the requested path. A connection refusal happens earlier.

**UZ** HTTP request'da client nima qilmoqchi ekanini method orqali, qaysi resurs kerakligini esa path orqali bildiradi. Server response'da status code, header'lar va kerak bo'lsa body yuboradi. HTTP/1.1 da header'lardan keyingi bo'sh satr body boshlanishini bildiradi. Masalan, 404 olsangiz, server bilan aloqa ishlagan: avval path'ni tekshiring. `Connection refused` bo'lsa, TCP connection ochilmagan va HTTP javobigacha yetib borilmagan.

### Read a real response / HTTP response'ni terminalda o'qish

**EN** Run the first block in a terminal. Run the second in another terminal on the same machine. Stop the server with Ctrl+C.

**UZ** Birinchi blok bilan serverni ishga tushiring. Uni ishlab turgan holda qoldirib, ikkinchi blokni boshqa terminalda bajaring. Mashq tugagach, server terminalida Ctrl+C bosing.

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

**UZ** Birinchi GET uchun status 200 keladi. Body'da olti bayt bor: `salom` va yangi satr belgisi. HEAD bilan shu resursning header'larini ko'rasiz, body yuborilmaydi. Oxirgi GET mavjud bo'lmagan faylni so'raydi va 404 oladi. Status code'ning birinchi raqami javob turini bildiradi: 1xx - oraliq xabar, 2xx - muvaffaqiyat, 3xx - redirect yoki cache tekshiruvi, 4xx - request bilan bog'liq xato, 5xx - serverdagi xato.

| Header / Header | English | O'zbekcha |
|---|---|---|
| Host | Selects the intended host on a shared HTTP/1.1 server. | Bir server bir nechta saytga xizmat qilsa, qaysi host uchun request kelganini bildiradi. |
| Content-Type | Identifies the media type and sometimes a text charset. | Body'dagi ma'lumotning media type'ini bildiradi. Matn uchun charset ham berilishi mumkin. |
| Content-Length | Counts bytes. For a compressed representation it counts the compressed bytes. | Body uzunligini baytlarda ko'rsatadi. Compression ishlatilsa, siqilgandan keyingi hajm olinadi. |
| Transfer-Encoding | HTTP/1.1 chunked framing lets the sender stream a body of initially unknown length. A zero-size chunk ends the data. | HTTP/1.1 da server hajmi hali noma'lum body'ni chunked formatda yubora oladi. Nol uzunlikdagi chunk data tugaganini bildiradi. |
| Accept-Encoding / Content-Encoding | The client lists supported encodings. The server names the one used, such as gzip. | Client Accept-Encoding orqali qaysi encoding'larni qabul qilishini aytadi. Server Content-Encoding orqali qaysi birini ishlatganini bildiradi, masalan gzip. |

### Keep-alive and stateless requests / HTTP keep-alive va stateless request

**EN** Two requests can share one HTTP/1.1 connection and save a second TCP handshake. The server must still determine the caller and permissions for each request. To observe reuse, run the local server below in the directory containing `hello.txt`, then run curl in a second terminal. Look for the connection reuse message before the second GET. This exercise uses Python 3.11 or newer.

**UZ** HTTP/1.1 keep-alive bilan ikkinchi GET avval ochilgan TCP connection orqali ketishi mumkin. Bu yana bir handshake uchun ketadigan vaqtni tejaydi. Bitta connection ishlatilsa ham, server har bir request uchun client'ning ruxsatini tekshiradi. Python 3.11 yoki yangiroq versiyada quyidagi serverni `hello.txt` turgan katalogdan ishga tushiring. Boshqa terminalda curl buyrug'ini bajaring va ikkinchi GET oldidan connection qayta ishlatilgani haqidagi satrni toping.

```sh
python3 -m http.server --protocol HTTP/1.1 --bind 127.0.0.1 8001
```

```sh
curl --noproxy '*' -v -o /dev/null http://127.0.0.1:8001/hello.txt -o /dev/null http://127.0.0.1:8001/hello.txt
```

**EN** For a packet-level view, capture your own exercise on the loopback interface in Wireshark. Apply the display filter `tcp.port == 8001`. Find the handshake, then the two GET requests on the same TCP stream. A separate `ping` measures ICMP reachability, while curl exercises the HTTP service.

**UZ** Wireshark'da loopback interface'ni tanlang va display filter sifatida `tcp.port == 8001` ni kiriting. Avval TCP handshake'ni, keyin aynan shu stream ichidagi ikkita GET'ni toping. `ping` host ICMP'ga javob berishini ko'rsatadi. HTTP xizmati javob berayotganini esa curl bilan tekshirasiz.

<a id="tls"></a>

## 7. TLS and HTTPS / TLS va HTTPS

**EN** With HTTPS over TCP, TLS runs between the TCP connection and HTTP. During a typical certificate-based handshake, the server presents a certificate chain and proves possession of the matching private key. The client checks the hostname, validity period and chain against its trust store. The peers establish symmetric traffic keys to protect application data. A digital signature authenticates a signed message. Encryption protects its confidentiality. SSL is the historical predecessor of TLS.

**UZ** HTTPS TCP orqali ishlaganda avval TCP connection ochiladi, keyin TLS handshake o'tadi, undan keyin HTTP request yuboriladi. Handshake paytida server certificate chain'ni taqdim etadi va private key o'zida ekanini isbotlaydi. Client hostname mosligini, sertifikat muddatini va chain ishonchli CA'ga borib taqalishini tekshiradi. Tomonlar trafikni himoyalash uchun symmetric key'lar hosil qiladi. Digital signature xabar haqiqiyligini tekshirishga, encryption esa mazmunini sir saqlashga xizmat qiladi. SSL - TLS'dan oldingi protokol.

```sh
openssl s_client -connect example.com:443 -servername example.com -verify_hostname example.com -verify_return_error </dev/null
```

**EN** SNI selects the hostname during negotiation. Read the negotiated protocol and verification result before interpreting any HTTP error.

**UZ** SNI orqali client TLS handshake vaqtida qaysi hostname bilan ishlamoqchi ekanini bildiradi. Buyruq natijasidan TLS versiyasi va certificate verification natijasini toping. Bu bosqichda xato bo'lsa, HTTP request hali yuborilmagan bo'ladi.

<a id="rest"></a>

## 8. REST APIs / REST API

**EN** Model resources with stable names such as `/books/27`. Each request carries the information needed to process it. GET reads a representation. POST to `/books` can create a book, returning 201 and its Location. PUT replaces the state at a known URL, PATCH describes an update, and DELETE removes the resource.

**UZ** Har bir kitob uchun `/books/27` kabi barqaror URL tanlang. GET shu kitob haqida ma'lumot oladi. Yangi kitob yaratish uchun client `/books` ga POST yuborishi mumkin. Server 201 qaytarib, yangi URL'ni `Location` header'ida beradi. PUT ma'lum URL'dagi resursni to'liq almashtiradi, PATCH uning bir qismini yangilaydi, DELETE esa o'chiradi.

**EN** Idempotency concerns the intended effect of repeating a request. Two identical PUTs can leave a book in the same state. Repeating a creation POST after a timeout may create a second book unless the API deduplicates it. For long lists, offset pagination is easy to navigate but inserts can shift page boundaries. A cursor based on a stable order and unique tie-breaker can resume after the last item. Compression reduces large JSON responses at the cost of CPU.

**UZ** Idempotency'ni kitob nomini yangilash orqali ko'rish oson: bir xil PUT ikki marta kelsa ham, oxirida kitobning nomi bir xil qoladi. Yaratish uchun yuborilgan POST'da esa timeout bo'lsa, birinchi urinishda kitob yaratilgan bo'lishi mumkin. Server takroriy request'ni tanimasa, retry ikkinchi nusxani yaratadi. Katta ro'yxat uchun offset pagination sodda, lekin orasiga yozuv qo'shilsa, sahifa chegaralari siljiydi. Cursor pagination oxirgi yozuvdan davom etadi. Buning uchun tartib barqaror bo'lishi, teng qiymatlar esa noyob ID bilan ajratilishi kerak. Compression katta JSON javobini kichraytiradi, evaziga CPU vaqtini oladi.

### Benchmarking pagination / Pagination tezligini o'lchash

**EN** To choose between 20 and 100 rows per page, fetch the same 100 rows under both settings. Keep the dataset, concurrency, connection reuse and cache state comparable. Record requests made, bytes transferred, time to first page and time to the final row. Over repeated runs report p95 latency together with failures. A fast first page can still mean a slow full export.

**UZ** Page size 20 yoki 100 bo'lganda aynan bir xil 100 ta yozuvni oling. Birinchi holatda beshta request kerak, ikkinchisida bitta. Ikkalasida ham dataset, parallel request'lar soni, connection reuse va cache holatini bir xil tuting. Birinchi sahifa qachon ko'rindi? Barcha yozuvlar qachon keldi? Shu ikki vaqtni alohida yozing. Takroriy sinovlarda uzatilgan baytlar, p95 latency va xatolar sonini ham solishtiring.

<a id="browser"></a>

## 9. Building a simple browser / Oddiy brauzer yaratish

![Relative redirect followed by rendering / Nisbiy redirect va sahifani ko'rsatish](images/diagrams/browser-redirect.svg)

[Editable browser diagram / Brauzer chizmasini tahrirlash](images/diagrams/browser-redirect.excalidraw)

| Step / Qadam | English | O'zbekcha |
|---|---|---|
| 1. URL | Split the scheme, hostname, port, path and query. For an empty path send a slash. The fragment stays in the browser. | URL'dan scheme, host, port, path va query'ni ajrating. Path bo'sh bo'lsa, `/` yuboring. Fragment serverga yuborilmaydi. |
| 2. Connection / 2. Connection | Resolve the host, connect to the port and establish TLS for HTTPS. Set a timeout. | DNS orqali host manzilini toping va portga TCP connection oching. HTTPS bo'lsa, TLS handshake bajaring. Timeout belgilang. |
| 3. Request / 3. Request | Send the request line and Host header, including a non-default port when applicable. | Request line va Host header'ini yuboring. Port standart qiymatdan farq qilsa, Host ichida portni ham ko'rsating. |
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
| HTTP/1.1 | Browsers can reuse TCP connections and open several in parallel. With pipelining, responses on one connection must arrive in request order. | Brauzer bitta TCP connection'ni qayta ishlatishi yoki bir nechtasini parallel ochishi mumkin. HTTP pipelining ishlatilsa, bitta connection ichidagi response'lar request tartibida keladi. |
| HTTP/2 | Frames from several streams share one TCP connection. A lost TCP segment can delay delivery of frames from any stream behind that gap. | Bir nechta HTTP stream bitta TCP connection orqali o'tadi. TCP segment yo'qolsa, undan keyin kelgan baytlar boshqa stream'ga tegishli bo'lsa ham kutadi. |
| HTTP/3 | HTTP uses QUIC streams over UDP with TLS 1.3. Loss on one stream can be repaired while another stream delivers available data. Streams still share congestion limits. | HTTP/3 UDP ustidagi QUIC stream'laridan va TLS 1.3 dan foydalanadi. Bitta stream yo'qolgan data'ni kutayotganida boshqasi tayyor data'ni yetkaza oladi. Congestion limit esa ular uchun umumiy. |

**EN** When a phone moves from Wi-Fi to mobile data, its IP and port can change. QUIC connection IDs let endpoints recognize the connection on the new path. The new path must be validated for migration to succeed.

**UZ** Telefon Wi-Fi'dan mobil internetga o'tganda IP manzil va port o'zgarishi mumkin. QUIC connection ID orqali yangi yo'ldagi trafik avvalgi connection'ga tegishli ekanini taniydi. Yangi yo'l tekshirilgach, aloqa shu yo'lda davom etishi mumkin. Bu connection migration deyiladi.

<a id="security"></a>

## 11. Network security / Tarmoq xavfsizligi

**EN** Place controls where the relevant information is visible. A firewall can restrict source networks and ports. Network access control governs device admission, and a VPC separates network segments. A reverse proxy or WAF can inspect HTTP after TLS termination. The application still checks identity, permissions and input for every protected operation. An authenticated SSH tunnel can carry maintenance traffic to an internal service.

**UZ** Firewall qaysi tarmoq va portlardan trafik o'tishini belgilaydi. NAC qurilmani tarmoqqa kiritish shartlarini boshqaradi, VPC esa tarmoq qismlarini ajratishga yordam beradi. TLS termination'dan keyin reverse proxy yoki WAF HTTP request'ni ko'ra oladi. Resursga kirish huquqini ilovaning o'zi tekshiradi: kim murojaat qildi, shu amalni bajarishi mumkinmi, kiruvchi ma'lumot to'g'rimi? Ichki xizmatga texnik xizmat ko'rsatishda autentifikatsiyalangan SSH tunnel ishlatilishi mumkin.

| Observation / Kuzatuv | Defensive interpretation / Himoya nuqtayi nazari |
|---|---|
| Unexpected certificate or HTTP downgrade / Kutilmagan certificate yoki HTTPS'dan HTTP'ga o'tish | Check the requested name, trust chain and HTTPS policy. HSTS helps browsers enforce HTTPS. / So'ralgan hostname, certificate chain va HTTPS sozlamalarini tekshiring. HSTS brauzerga domen uchun HTTPS ishlatishni talab qiladi. |
| Unexpected ARP or DNS mapping / ARP yoki DNS mosligi kutilganidan farq qiladi | Compare against known gateway and authoritative DNS data. Investigate configuration changes and possible spoofing. / Natijani gateway'ning ma'lum manzili va authoritative DNS server'dagi record bilan solishtiring. Sabab konfiguratsiya o'zgarishi yoki spoofing bo'lishi mumkin. |
| Large SYN backlog, UDP volume or many slow connections / SYN backlog, UDP traffic yoki sekin connection'lar ko'payishi | Compare traffic with normal demand. Apply connection deadlines, capacity limits and upstream filtering as appropriate. Distributed floods may involve botnets. / Trafikni odatdagi yuk bilan solishtiring. Holatga qarab connection timeout, resurs limitlari va upstream filtering qo'llanadi. Taqsimlangan trafik manbalaridan biri botnet bo'lishi mumkin. |

<a id="backend"></a>

## 12. Backend infrastructure / Backend infratuzilmasi

**EN** Follow `GET /books/27`. A reverse proxy accepts the public connection, terminates TLS and routes the request to a healthy backend. A forward proxy acts on behalf of an outgoing client. Load balancers can use round robin for similar instances, weights for unequal capacity or least connections for uneven workloads.

**UZ** `GET /books/27` avval reverse proxy'ga keladi. U TLS connection'ni qabul qilib, request'ni ishlayotgan backend'ga uzatadi. Forward proxy esa client nomidan tashqariga chiqadi. Load balancer qaysi backend'ni tanlashi vazifaga bog'liq: round robin request'larni navbat bilan beradi, weighted round robin quvvati kattaroq serverga ko'proq beradi, least connections faol connection'lari eng kam serverni tanlaydi.

![Layer 7 routing by request path / Request path bo'yicha routing](images/diagrams/layer7-routing.png)

| Decision / Qaror | English | O'zbekcha |
|---|---|---|
| Cache / Cache | Look up book 27 in Redis. On a miss, read the database and cache the result with an expiry. After an update, invalidate or refresh the key to limit stale reads. | 27-kitobni avval Redis'dan qidiring. Cache miss bo'lsa, database'dan olib, TTL bilan cache'ga yozing. Kitob yangilanganda eski javob qaytmasligi uchun cache key'ni o'chiring yoki yangilang. |
| Rate limit / Rate limit | Bound requests per client in a time window. A token bucket allows a limited burst. HTTP 429 can tell the client to slow down. | Har bir client uchun ma'lum vaqt ichida nechta request o'tishini belgilang. Token bucket qisqa burst'ga ruxsat beradi. Limitga yetgan client 429 olishi mumkin. |
| Circuit breaker / Circuit breaker | Repeated dependency failures open the circuit. Requests fail quickly until a half-open trial succeeds and closes it again. | Bog'liq service ketma-ket xato bersa, circuit breaker open holatiga o'tadi va yangi chaqiruvlarni darhol rad etadi. Birozdan keyin half-open holatida sinov request'i o'tadi. Sinov muvaffaqiyatli bo'lsa, breaker closed holatiga qaytadi. |
| Minimal HTTP server | Accept a TCP connection, parse the request line and headers within size limits, read the framed body, dispatch the method and write a complete response. | TCP connection'ni qabul qiling. Request line va header'larni hajm limiti bilan o'qing. Framing bo'yicha body'ni oling, method uchun handler'ni tanlang va response yozing. |

### Following a request through a proxy / So'rovni proxy orqali kuzatish

**EN** An L4 balancer selects a backend for a transport connection. An L7 HTTP proxy can select a backend for each request using the host or path. For example, route `/images/` to a cache and `/orders/` to an application. A small reverse proxy first checks the request against policy, selects a healthy upstream, forwards the request with a deadline, then streams the response back. A timeout at the upstream and a local rate-limit rejection are different events in the logs. [Go proxy example](labs/go-proxy/proxy.go)

**UZ** L4 load balancer bitta transport connection uchun backend tanlaydi. L7 proxy esa HTTP header va path'ni o'qiy oladi. Shu sababli `/images/` request'ini cache'ga, `/orders/` request'ini ilovaga yuborishi mumkin. Reverse proxy kirish qoidalarini tekshiradi, upstream tanlaydi va unga request yuboradi. Log'da ikki holatni farqlang: request proxy'dagi rate limit'dan o'tmadimi yoki upstream javob berishga ulgurmadi? [Go proxy kodi](labs/go-proxy/proxy.go)

### Sharing capacity fairly / Rate limit va token bucket

**EN** A single busy tenant can consume a shared quota. With a token bucket per tenant, capacity 10 and refill 2/s, an idle tenant can send ten requests immediately, then regain one token every half second. A leaky-bucket queue instead releases work at a steady rate and rejects arrivals when full. If three proxy instances share a quota in Redis, refill, check and debit must be atomic. Otherwise two instances can both spend the same last token.

**UZ** Bitta faol client boshqalarga ajratilgan quvvatni ham ishlatib yubormasligi uchun har biriga alohida rate limit qo'yish mumkin. Token bucket'da har bir request bitta token sarflaydi. Sig'im 10, refill rate soniyasiga 2 bo'lsa, to'la bucket ketma-ket 10 ta request'ni o'tkazadi. Keyin har yarim soniyada bitta token qo'shiladi. Leaky bucket esa navbatdan ishlarni bir maromda chiqaradi va joy qolmasa yangi ishni rad etadi. Uchta proxy bitta Redis limitini ishlatsa, tokenni yangilash, tekshirish va sarflash bitta atomic operation bo'lishi kerak. Aks holda ikkita proxy bitta tokenni sarflab qo'yishi mumkin.

<a id="journey"></a>

## 13. From the user to the server / Foydalanuvchidan servergacha

**EN** Consider a fresh HTTPS visit to `/books/27` over HTTP/1.1, with an edge proxy and no cached page. Each row identifies the next decision and the evidence available at that boundary.

**UZ** Brauzer `/books/27` sahifasini birinchi marta ochyapti. Sahifa cache'da yo'q, server oldida edge proxy bor. Quyidagi jadvalda bitta HTTPS request'ni HTTP/1.1 orqali yuborilgandan sahifa ekranda ko'ringuncha kuzating.

| Stage / Bosqich | English | O'zbekcha |
|---|---|---|
| URL and DNS / URL va DNS | The browser splits host, path and query. The resolver supplies candidate addresses. Check DNS records and TTL when the wrong address appears. | Brauzer URL'dan host, path va query'ni ajratadi. Resolver mumkin bo'lgan IP manzillarini qaytaradi. Manzil noto'g'ri ko'rinsa, DNS record va TTL'ni tekshiring. |
| Route and link / Route va link | The host picks a route by destination prefix, typically the most specific match. On Ethernet it finds the next hop's link address using ARP for IPv4 or Neighbor Discovery for IPv6. Routers select the next hop again. | Host routing table'dan destination IP'ga mos eng aniq prefix'ni tanlaydi. Ethernet'da keyingi hop'ning MAC manzili IPv4 uchun ARP, IPv6 uchun Neighbor Discovery orqali topiladi. Har bir router keyingi hop'ni o'zi tanlaydi. |
| TCP and TLS / TCP va TLS | A client port and server port identify the endpoints. TCP establishes the stream. TLS verifies the service identity and negotiates keys. A reused connection can skip this setup. | TCP client bilan server orasida stream ochadi. TLS handshake paytida client server nomini tekshiradi va tomonlar key'larni kelishib oladi. Avvalgi connection ishlatilsa, bu jarayon takrorlanmasligi mumkin. |
| Edge and app / Edge proxy va ilova | The proxy chooses an upstream and starts a deadline. The app authenticates, authorizes the book lookup, then reads cache or database. Propagate a request ID across these hops. | Edge proxy upstream tanlaydi va deadline belgilaydi. Ilova client'ni taniydi, kitobni o'qish huquqini tekshiradi, keyin cache yoki database'dan o'qiydi. Bir request ID'ni barcha service'larga uzating. |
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

**UZ** curl vaqtlarni ish boshlagan paytdan hisoblaydi. Masalan, yangi bevosita connection uchun `time_appconnect - time_connect` taxminan TLS handshake qancha vaqt olganini ko'rsatadi. Time to first byte (TTFB) ichiga tarmoqdagi yo'l va serverdagi ish ham kiradi. Shundan qancha vaqt database'ga ketganini bilish uchun request ID bo'yicha log yoki trace'ni ko'ring.

<a id="build"></a>

## 14. Build a server and proxy / Server va proxy qurish

**EN** Build one request path with interchangeable implementations. The client calls the proxy on 8080. The proxy makes a separate TCP connection to the origin on 9001. Run commands from the repository root, choosing one origin and one proxy in separate terminals. Both origins implement a small GET-only HTTP/1.x service and close after each response.

**UZ** Bitta terminalda origin server, boshqasida reverse proxy ishga tushadi. Client 8080-portdagi proxy'ga murojaat qiladi. Proxy alohida TCP connection ochib, request'ni 9001-portdagi origin server'ga uzatadi. Buyruqlarni repo ildizidan bajaring. Jadvaldan bittadan origin va proxy tanlang. Masalan, Python proxy bilan Go origin'ni birga ishlatib ko'ring: ikkalasi ham HTTP orqali gaplashadi. Ikkala origin ham GET'ga javob bergach connection'ni yopadi.

| Component / Qism | Run / Ishga tushirish | Design / Tuzilishi |
|---|---|---|
| [Python origin](labs/request-path/origin.py) | `python3 labs/request-path/origin.py` | Read bounded lines, find the blank line, route and serialize the response / Request line va header'larni limit bilan o'qiydi, path bo'yicha javob tanlaydi va response'ni baytlarga aylantirib yuboradi. |
| [Go origin](labs/request-path/origin.go) | `go run labs/request-path/origin.go` | TCP accept loop, one goroutine per connection, standard HTTP parser and explicit response framing / Accept loop har bir TCP connection uchun goroutine ochadi. HTTP parser request'ni o'qiydi. Kod status, header va body'ni yozadi. |
| [Python reverse proxy](labs/request-path/proxy.py) | `python3 labs/request-path/proxy.py` | A fixed upstream, GET path and query forwarding, a 64 KiB text response limit / Bitta upstream'ga GET path va query'ni uzatadi. Matnli response uchun limit 64 KiB. |
| [Go reverse proxy](labs/go-proxy/proxy.go) | `(cd labs/go-proxy && UPSTREAMS=http://127.0.0.1:9001 go run .)` | Middleware, round robin for multiple configured upstreams, streaming responses / Middleware request'ni tekshiradi. Bir nechta upstream bo'lsa, round robin bilan tanlaydi va response'ni stream qilib qaytaradi. |

```sh
curl -i http://127.0.0.1:9001/hello
curl -i 'http://127.0.0.1:8080/hello?lang=uz'
curl -i http://127.0.0.1:8080/missing
```

**EN** Expect 200 with six body bytes (`salom` plus a newline) for the first two requests, then 404. Stop only the origin and repeat the second request. A 502 now comes from the proxy because its upstream connection failed. The Go demo also has a five-request rate limit per window by default. A 429 is a separate outcome from a failed connection.

**UZ** Dastlabki ikki GET uchun 200 va bir xil body keladi: `salom` hamda yangi satr, jami olti bayt. Uchinchi GET uchun origin 404 qaytaradi. Endi faqat origin'ni to'xtating va ikkinchi GET'ni takrorlang. Bu safar 502'ni proxy qaytaradi, chunki upstream'ga ulana olmadi. Go proxy'da har bir client IP uchun standart limit 60 soniyada beshta request. 429 ko'rsangiz, rate limit ishlagan.

<a id="realtime"></a>

## 15. Real-time systems / Real vaqt tizimlari

| Topic / Mavzu | English | O'zbekcha |
|---|---|---|
| WebSocket | In a chat, either endpoint can send a message on an open WebSocket. Give messages IDs. On reconnect, the client can request messages after the last ID it saw. Bound the send queue for slow readers. | Ochiq WebSocket orqali ikkala tomon ham xabar yubora oladi. Xabarga ID bersangiz, client qayta ulanganda oxirgi ko'rgan ID'dan keyingi xabarlarni so'ray oladi. Sekin client uchun send queue hajmini cheklang. |
| Service communication / Service-to-service communication | Checkout may need an immediate stock reservation via request and response. Sending the receipt can follow asynchronously. If a queue delivers the same order event twice, use its ID to prevent duplicate receipts. | Checkout buyurtmani tasdiqlashdan oldin stock service'dan javob kutishi mumkin. Chekni esa keyinroq event orqali yuborish mumkin. Bir xil event takror kelsa, event ID orqali takroriy chek yaratilishining oldi olinadi. |
| Tunneling / Tunneling | A tunnel carries an inner stream over an outer connection. In a managed service link, authenticate both endpoints, restrict permitted destinations and close both sides when the session ends. The outer connection and inner service can fail independently. | Tunnel ichki stream'ni tashqi connection orqali tashiydi. Service'lar o'rtasida ikkala endpoint'ni tekshiring va ruxsat etilgan destination'larni cheklang. Tunnel ishlayotgan bo'lsa ham ichkaridagi service javob bermasligi mumkin. |

### WebSocket room / WebSocket orqali suhbat

**EN** A browser starts an HTTP/1.1 WebSocket handshake. If the server accepts the upgrade it returns 101. The connection then carries frames in both directions. A text message may span frames, and a socket read may end in the middle of a frame. The library handles framing, masking and ping/pong. Our server handles room membership and broadcasts. Open a listening client before sending a message from another terminal.

**UZ** Client HTTP/1.1 request orqali WebSocket upgrade so'raydi. Server rozilik bildirsa, `101 Switching Protocols` qaytaradi. Shundan keyin ikkala tomon ham istalgan payt xabar yubora oladi. Xabar bir nechta WebSocket frame'dan iborat bo'lishi mumkin, socket'dan bir marta o'qish esa frame o'rtasida tugashi mumkin. Kutubxona framing, masking va ping/pong bilan ishlaydi. Bizning kod chatga kim ulanganini saqlaydi va xabarni barchaga yuboradi. Avval bir terminalda tinglovchi client'ni oching, keyin boshqasidan xabar yuboring.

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

**UZ** Ikkala terminalda ham `salom` chiqadi. Client uzilib qolsa, shu orada yuborilgan xabarlarni olmaydi. Chat tarixi kerak bo'lsa, har bir xabarni sequence number bilan saqlang. Client qayta ulanganda oxirgi olgan raqamini aytadi va undan keyingi xabarlarni oladi. Chat bir nechta serverda ishlasa, boshqa serverga ulangan client'lar ham xabar olishi uchun serverlar o'rtasida umumiy message feed kerak. [Chat server va client kodi](labs/request-path/chat.py)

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

**EN** For a real synchronous hop, run the stock and checkout services in separate terminals and call checkout. It queries stock over HTTP, carries a request ID and returns JSON. Stop stock and repeat: checkout now returns 502. The read indicates current availability. An actual reservation would need an atomic inventory update. [Two-service HTTP example](labs/request-path/services.py)

**UZ** `checkout` va `stock` - alohida portlarda ishlaydigan ikkita service. Client `/quote/27` ni faqat checkout'dan so'raydi. Checkout o'zi stock'ga `GET /stock/27` yuboradi va javob kelgandan keyin client'ga JSON qaytaradi. Bu synchronous call: checkout o'z javobini berishi uchun stock'ni kutadi. Misol mahsulot borligini tekshiradi. Uni band qilish kerak bo'lsa, zaxirani ham atomar ravishda yangilash lozim. [Ikkita service kodi](labs/request-path/services.py)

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

**UZ** Javobdagi `X-Request-ID` ni ikkala terminal log'idan qidiring: bitta ID orqali ikkala service'dagi ishni bog'lay olasiz. Stock'ni to'xtatib yana urinib ko'ring. Checkout connection ocha olmagani uchun 502 qaytaradi. Agar stock connection'ni qabul qilsa-yu, timeout tugaguncha javob bermasa, checkout 504 qaytaradi. Ikkalasi ham xizmatdagi xato. Mahsulot tugaganida esa muvaffaqiyatli javobda `in_stock: false` kelishi mumkin.

### Asynchronous delivery / Asynchronous delivery va outbox

**EN** Checkout needs a stock reservation before it confirms an order. Give that synchronous call a deadline within the caller's remaining time budget. If a reply is lost after reservation, reconcile using the same order ID. A receipt can arrive later. Commit the order and an outbox event together, then have a worker deliver the event. A crash between the receipt commit and the delivery acknowledgement can cause redelivery.

**UZ** Buyurtmani tasdiqlash uchun mahsulotni avval band qilish kerak. Bu synchronous call uchun deadline client kutishga tayyor bo'lgan vaqtdan oshmasin. Mahsulot band bo'lib, javob yo'lda yo'qolsa, qayta urinishdan oldin o'sha order ID bo'yicha holatni tekshiring. Chekni esa keyinroq yuborish mumkin: buyurtma va outbox event bitta transaction'da saqlanadi, worker event'ni keyin yetkazadi. Chek yaratilganidan keyin ACK yo'qolsa, o'sha event qayta kelishi mumkin.

```sh
python3 labs/request-path/outbox.py
# delivery 1: 1 receipt(s) created
# delivery 2: 0 receipt(s) created
```

**EN** The demo uses two independent SQLite stores and simulates message delivery in one process. A unique event ID on the receiving side makes the second delivery harmless. To diagnose a delayed receipt, follow one order ID across the request log, pending outbox and receipt store. [Transaction and replay code](labs/request-path/outbox.py)

**UZ** Misolda buyurtma va cheklar ikkita alohida SQLite database'da saqlanadi. Event yetkazilishi bitta process ichida modellashtirilgan. Birinchi urinishda chek yoziladi, lekin ACK yo'qolgandek qilinadi. Ikkinchi urinishda ham o'sha event ID keladi. Cheklar jadvalida bu ID uchun unique constraint bor, shuning uchun ikkinchi chek yaratilmaydi. Chek kechiksa, order ID orqali request log, outbox va cheklar jadvalini tekshiring. [Outbox va retry kodi](labs/request-path/outbox.py)

### Build a local tunnel / Lokal tunnelni noldan qurish

```text
curl -> TCP 127.0.0.1:9081 -> [length | bytes] -> Unix socket
                                                       |
       HTTP origin 127.0.0.1:9001 <- decoded TCP bytes <-+
```

**EN** Start either origin from section 14. The tunnel inlet takes bytes from the client and sends frames through a private Unix socket. The outlet reads the two-byte big-endian length, reads exactly that many bytes and forwards them to the fixed origin. Replies take the same path in reverse. A zero-length frame closes the sending half so that a client can finish writing and still read a reply. This local Unix exercise uses Python 3.11+ and a 15-second session deadline.

**UZ** 14-bo'limdagi origin server'lardan birini oching. Tunnel'ning kirish tomoni client'dan baytlarni olib, har bir blok oldiga uning hajmini ikki baytda yozadi. Shu frame yopiq Unix socket orqali chiqish tomoniga boradi. Chiqish tomoni avval uzunlikni big-endian tartibida o'qiydi, keyin aynan shuncha baytni olib origin'ga yuboradi. Javob teskari yo'ldan keladi. Uzunlik nol bo'lsa, faqat shu yo'nalishda yuborish tugagan: client javobni o'qishda davom eta oladi. Mashq Python 3.11+ talab qiladi. Har bir session uchun deadline 15 soniya.

```sh
python3 labs/request-path/tunnel.py
# Another terminal / Boshqa terminal
curl -i http://127.0.0.1:9081/hello
```

**EN** The expected response is 200 with the body `salom`. The tunnel forwards bytes without interpreting the HTTP path. The reverse proxy in section 14 parses the request and can make routing decisions from it. [Tunnel encoder, decoder and relay](labs/request-path/tunnel.py)

**UZ** `curl` natijasida status 200, body esa `salom` bo'ladi. Tunnel HTTP path'ni bilishi shart emas: u baytlarni olib, boshqa tomonga yetkazadi. 14-bo'limdagi reverse proxy esa HTTP request'ni o'qiydi va path bo'yicha upstream tanlay oladi. [Tunnel kodi](labs/request-path/tunnel.py)

<a id="wrk"></a>

## 16. Benchmark with wrk / wrk bilan yuklamani o'lchash

**EN** Start with a single successful request and a short baseline on your local origin. A load test measures behavior at a chosen demand. A stress test increases demand in controlled steps to find where latency, errors or throughput change. Record that transition as well as the peak. Stop the run if the machine or service exceeds the limits chosen for the experiment.

**UZ** Avval lokal endpoint bitta request'ga to'g'ri javob berishini tekshiring. Keyin kichik load test bilan boshlang: tanlangan yuklamada latency va throughput qancha? Stress test'da yuklamani bosqichma-bosqich oshirasiz. Qaysi bosqichda latency oshdi, xatolar boshlandi yoki throughput o'sishdan to'xtadi? Shu nuqtani va o'sha paytdagi resurs sarfini yozing. Tajriba uchun belgilangan chegaraga yetganda sinovni to'xtating.

```sh
# Section 14 local origin / 14-bo'limdagi lokal server
curl -i http://127.0.0.1:9001/hello
wrk -t1 -c2 -d1s http://127.0.0.1:9001/hello
wrk -t1 -c4 -d5s --latency http://127.0.0.1:9001/hello
```

**EN** In the recorded Express.js and Go comparison, each server ran separately at the same local address. The recorded command was:

**UZ** Quyidagi tajribada avval Express.js, keyin Go server bir xil lokal manzilda ishga tushirilgan. Har bir server uchun bir xil buyruq bajarilgan.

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


**EN** For these two runs the Go endpoint completed about 22.5 times as many requests per second. The screenshot gives the overall `Requests/sec` below the thread statistics. It also shows different transfer totals. To interpret the gap, compare status, payload and headers, keep-alive behavior, worker count, CPU use and versions. Both runtimes have garbage collection. Profiling is needed to attribute a bottleneck to the event loop, scheduling or application code. The original handlers and hardware settings are unspecified, so the screenshot is a recorded observation.

**UZ** Bu ikki sinovda Go endpoint'ining throughput qiymati taxminan 22.5 baravar yuqori chiqqan. Umumiy natijani terminaldagi `Requests/sec` qatoridan oling. Yuqoridagi `Thread Stats` alohida thread'lar statistikasini ko'rsatadi. Uzatilgan baytlar hajmi ham farq qilgan. Sababini tekshirish uchun status, body, header'lar, keep-alive, worker'lar soni, CPU sarfi va versiyalarni solishtirish kerak. Ikkala runtime'da ham garbage collector bor. Bottleneck event loop, scheduler yoki handler ichidami - buni profiling ko'rsatadi. Asl handler'lar va apparat sozlamalari berilmagan.

**EN** To compare your own implementations, use the same endpoint, response bytes and connection policy. Warm up each server, alternate their run order and repeat each configuration. Keep successful statuses, timeout and other errors alongside RPS and p95/p99. The teaching origins in section 14 close each response, so their timings include fresh connections. Running the load generator on the same host also shares CPU capacity with the server.

**UZ** Taqqoslashda endpoint, response hajmi va connection reuse siyosatini bir xil qiling. Har bir serverga avval warm-up uchun request yuboring. Keyin test tartibini almashtirib, har birini bir necha marta takrorlang. RPS bilan birga p95 va p99 latency, muvaffaqiyatli javoblar, timeout va boshqa xatolarni yozing. 14-bo'limdagi origin har bir javobdan keyin connection'ni yopadi, demak o'lchovga keyingi connection'ni ochish vaqti ham kiradi. Load generator va server bitta host'da ishlasa, ikkalasi ham shu host'ning CPU resursidan foydalanadi.

## Reading and illustration credits / Manbalar

- [TCP](https://www.rfc-editor.org/rfc/rfc9293), [DNS](https://www.rfc-editor.org/rfc/rfc1034), [HTTP](https://www.rfc-editor.org/rfc/rfc9110), [TLS](https://www.rfc-editor.org/rfc/rfc8446), [QUIC](https://www.rfc-editor.org/rfc/rfc9000), [WebSocket](https://www.rfc-editor.org/rfc/rfc6455).
- Layer 7 routing illustration / Layer 7 marshrutlash rasmi: [ByteByteGo](https://blog.bytebytego.com/p/how-databricks-implemented-intelligent).
- Client-server and P2P illustration from the author's study notes / Client-server va P2P rasmi muallifning o'quv qaydlaridan olindi.
