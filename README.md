# Görünmeyen Süreç / The Missing Process

**Yalnızca eğitim amaçlıdır. / For educational purposes only.**

[Türkçe](#türkçe) · [English](#english) · [Python örneği / Python example](#python)

## Çevrimdışı laboratuvar / Offline lab

[process_lab.py](process_lab.py) · Python 3.9+

```sh
python process_lab.py
python process_lab.py --case 6 --lang en
```

**Türkçe** · Altı kurgu kaydı aynı makinenin başlangıç kaydıyla karşılaştır. Her süreç `(PID, başlangıç saati)` çiftidir. L soldaki referansı, R seçilen kaydı gösterir. `L − R` yalnızca referansta görülen kimliklerdir. Program bellekteki örneklerle çalışır.

**English** · Compare six fictional snapshots against a baseline from the same host. Every process is a `(PID, start time)` pair. L is the reference and R is the selected snapshot. `L − R` lists identities seen only in the reference. The program uses built-in data.

| # | Önce tahmin et | Predict before running |
| --- | --- | --- |
| 1 | Kayıtlar uyuşursa hangi zaman aralığını açıklayabilirsin? | What interval does agreement cover? |
| 2 | Eksik hizmeti hangi kayıtla araştırırsın? | Which record could explain the missing service? |
| 3 | Üç saniye içinde ne değişebilir? | What might change in three seconds? |
| 4 | Konteyner ve makine aynı süreçleri görür mü? | Do host and container have the same view? |
| 5 | A kaynağının iki kopyası kaç bağımsız gözlem sağlar? | How many independent observations do two copies of A provide? |
| 6 | PID 1842 iki listede de var. Başlangıç saati neyi değiştiriyor? | Both lists contain PID 1842. What changes when you include start times? |

<details>
<summary>6. vaka çözümü / Case 6 walkthrough</summary>

09:42:17’de başlayan kayıt yalnızca L’de, 10:00:02’de başlayan kayıt yalnızca R’de görünür. PID üzerinden yapılan karşılaştırma bu farkı kaçırır. Zaman aralığındaki çıkış ve yeniden başlama kayıtlarını iste.

The identity starting at 09:42:17 appears only in L. The one starting at 10:00:02 appears only in R. A PID-only comparison would miss the change. Ask for exit and restart records between the two samples.

</details>

## Türkçe

Rootkit, bir sistemdeki süreçlerin, dosyaların veya bağlantıların varlığını saklamak için kullanılabilen bir yazılım veya teknikler bütünüdür. Kullanıcı alanında bir gözlem aracının sunduğu liste yanıltıcı olabilir. Çekirdek düzeyinde ise aynı bilgiyi sağlayan birden fazla araç, aynı güvenilmez kaynağa dayanabilir. Bu yüzden iki komutun aynı sonucu vermesi, iki bağımsız gözlem sayılmaz. [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)

| Linux yolu | Ne içerir? |
| --- | --- |
| `/etc` | Makineye özgü yapılandırma dosyaları. |
| `/usr/bin` | Kullanıcıların çalıştırdığı komutların çoğu. |
| `/boot` | Önyüklemede kullanılan dosyalar. |
| `/proc/<PID>/status` | Çekirdeğin bir süreç için sunduğu durum bilgisi. `/proc` sanal bir dosya sistemidir. |

Kaynaklar [Dosya Sistemi Hiyerarşisi Standardı](https://specifications.freedesktop.org/fhs/latest/) ve [Linux çekirdeği /proc belgeleri](https://www.kernel.org/doc/html/latest/filesystems/proc.html).

### Alıştırma

[Aşağıdaki kodu](#python) bir Python 3 oturumunda çalıştır. Simülasyon yalnızca bellekteki kurgu listeleri karşılaştırır ve sonucu ekrana yazar. İlk senaryoda iki kaynak aynı anı temsil eder ve `1842` yalnızca bağımsız kayıtta görünür. İkinci senaryoda kayıtlar üç saniye arayla alınmıştır ve aynı fark kısa ömürlü bir süreçten kaynaklanabilir.

Bir incelemede önce kaynakların zamanını, görünürlük kapsamını ve gerçekten bağımsız olup olmadığını doğrula. Şüphe sürerse güvenilir dosya bütünlüğü kayıtları ve merkezi günlükler gibi başka kanıtlar ara. PID yeniden kullanılabildiği için mümkünse kimliği süreç başlangıç zamanı ile birlikte karşılaştır. [Linux çekirdeği /proc belgeleri](https://www.kernel.org/doc/html/latest/filesystems/proc.html), [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)

## English

A rootkit is software or a set of techniques that can conceal processes, files, or connections on a system. At the user-space level, an inspection tool can present a misleading list. At the kernel level, several tools may rely on the same compromised source. Agreement between two commands therefore provides limited evidence when both share a source. [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)

| Linux path | What does it contain? |
| --- | --- |
| `/etc` | Host-specific configuration files. |
| `/usr/bin` | Most user commands. |
| `/boot` | Files used during boot. |
| `/proc/<PID>/status` | Process status information exposed by the kernel. `/proc` is a virtual filesystem. |

Sources [Filesystem Hierarchy Standard](https://specifications.freedesktop.org/fhs/latest/) and [Linux kernel /proc documentation](https://www.kernel.org/doc/html/latest/filesystems/proc.html).

### Exercise

Run the [code below](#python) in Python 3. The simulation compares fictional lists in memory and prints the result. In the first scenario, both sources represent the same instant and only the independent record contains PID `1842`. In the second, the records were taken three seconds apart and a short-lived process could explain the same discrepancy.

During an investigation, verify each source's timestamp, visibility scope, and independence. If the discrepancy remains suspicious, look for corroboration in trusted file integrity records and centralized logs. PIDs can be reused, so include process start times in the comparison when available. [Linux kernel /proc documentation](https://www.kernel.org/doc/html/latest/filesystems/proc.html), [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)

## Python

```python
senaryolar = [
    ("Aynı an / Same instant", [101, 712], [101, 712, 1842]),
    ("Üç saniye arayla / Three seconds apart", [101, 712], [101, 712, 1842]),
]

for başlık, yerel_kayıt, bağımsız_kayıt in senaryolar:
    yalnızca_bağımsız_kayıtta = sorted(set(bağımsız_kayıt) - set(yerel_kayıt))
    print(başlık)
    print("  Yalnızca bağımsız kayıtta / Only in the independent record:",
          yalnızca_bağımsız_kayıtta)
```

Her iki senaryoda da fark `[1842]` çıkar. Aynı çıktı, kayıtların nasıl alındığına bağlı olarak farklı yorumlanabilir.

Both scenarios report `[1842]`. How the records were collected determines how to interpret that result.

## Bulguyu doğrulama / Corroborating a finding

### Türkçe

1. **Ölçümleri eşleştir.** Aynı makineyi ve aynı zaman aralığını karşılaştır. Yerel kaydın ana makineden mi konteynerden mi alındığını ve hangi süreçleri görmesine izin verildiğini not et. Farklı PID ad alanları veya süreç erişim izinleri farklı listeler üretebilir. [Linux çekirdeği /proc belgeleri](https://www.kernel.org/doc/html/latest/filesystems/proc.html)
2. **Bağımsız kanıt ara.** İki araç aynı çekirdek verisini okuyorsa görüşleri bağımsız sayılmaz. Önceden merkezi sisteme gönderilmiş bir hizmet başlatma günlüğü veya güvenilir bir dosya bütünlüğü kaydı gibi farklı bir kaynağa bak. Her kaynağın hangi soruyu yanıtladığını belirle. Örneğin bir ağ kaydı bağlantıyı gösterebilir, ancak süreç kimliğini kendi başına doğrulamaz. [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)
3. **Olağan değişiklikleri hesaba kat.** Beklenmeyen bir açılış dosyası veya çekirdek modülü kaydını yetkili güncelleme ve değişiklik kayıtlarıyla karşılaştır. Bulguyu saat, kaynak ve açıklamasıyla kaydet. Açıklanamayan bulguları olay müdahale ekibine ilet. [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)

**Mini vaka.** `1842` iki kayıtta da görünüyor. İlk kayıtta başlangıç saati 15.02.01, ikincisinde 15.02.12. PID aynı olsa da süreç kimliğinin eşleştiği doğrulanmadı. İlk sürecin kapanıp numaranın yeniden kullanılıp kullanılmadığını araştır. [Linux çekirdeği /proc belgeleri](https://www.kernel.org/doc/html/latest/filesystems/proc.html)

### English

1. **Match the observations.** Compare records from the same host and time window. Note whether each was collected from the host or a container and which processes the collector could see. Different PID namespaces or access permissions can produce different lists. [Linux kernel /proc documentation](https://www.kernel.org/doc/html/latest/filesystems/proc.html)
2. **Find independent evidence.** Two tools reading the same kernel data share a source. Check a separate source, such as a service-start event already forwarded to a central log or a trusted file integrity record. Identify what each source can establish. A network record can show a connection, for example, while process attribution requires additional evidence. [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)
3. **Account for routine changes.** Compare an unexpected boot file or kernel module record against approved updates and change records. Record the finding, timestamp, source, and explanation. Escalate unexplained findings to the incident response team. [MITRE ATT&CK T1014](https://attack.mitre.org/techniques/T1014/)

**Mini case.** PID `1842` appears in both records. Its start time is 15:02:01 in the first record and 15:02:12 in the second. The shared PID leaves the process identity unresolved. Check whether the first process exited and its PID was reused. [Linux kernel /proc documentation](https://www.kernel.org/doc/html/latest/filesystems/proc.html)

## Araştırma dosyası / Research dossier

### Türkçe

**Bir rootkit şüphesinde hangi kanıt neyi gösterir?**

| Kaynak veya kontrol | Sağladığı kanıt | Kapsam sınırı |
| --- | --- | --- |
| Merkezi günlükler | Sunucunun daha önce kayda geçirdiği olayları zaman çizelgesine yerleştirir. | Olay hiç üretilmediyse veya merkezi sisteme ulaşmadıysa boşluk kalır. Alınma saati, olay saatiyle aynı olmayabilir. [NIST SP 800-86, böl. 5 ve 7](https://csrc.nist.gov/pubs/sp/800/86/final) |
| Çekirdek modülü imzası | İmza zorunluysa, yüklenen modülün yapılandırılmış güven anahtarlarıyla doğrulanmasını sağlar. | İmzanın geçerli olması, modül davranışının güvenli olduğunu tek başına göstermez. Kapsam, modül yükleme yoludur. [Linux modül imzalama belgeleri](https://docs.kernel.org/admin-guide/module-signing.html) |
| IMA ölçümü ve doğrulaması | Ölçüm, politika kapsamındaki dosyaları kayda alır. Doğrulama, imza veya özet denetimi başarısız olduğunda politikaya göre erişimi engelleyebilir. | Yorum için hangi dosyaların, hangi olayda ve hangi politikayla kapsandığını bilmek gerekir. [Linux IMA: ölçüm ve doğrulama](https://ima-doc.readthedocs.io/en/latest/ima-concepts.html) |
| dm-verity | Salt okunur bir blok aygıtından okunan verilerin bütünlüğünü bir özet ağacıyla doğrular. | Koruma, güvenilir bir kök özete ve doğrulanan aygıta bağlıdır. Başka bir yazılabilir birim hakkında güvence vermez. [Linux dm-verity belgeleri](https://docs.kernel.org/admin-guide/device-mapper/verity.html) |

**Vaka, ilk 15 dakika.** Kurgu sunucu A için merkezi günlükte 21.04.08’de bir hizmet başlangıcı var. 21.04.10’da alınan yerel süreç listesinde hizmet görünmüyor. 21.04.11’deki ağ kaydında aynı sunucudan bir bağlantı var, ancak kayıtta PID bulunmuyor. İlk hipotezler hizmetin kısa süre çalışıp kapanması, süreç listesinin bir konteynerle sınırlı olması ve yerel görünümün güvenilmez olması. Her hipotez için bir sonraki gözlemi yaz. Örneğin merkezi günlükte hizmetin çıkış kaydını ara ve listenin hangi ad alanından geldiğini doğrula. Ağ bağlantısını hizmete atfetmek için ayrı bir eşleştirme kaydı gerekir. Bu verilerle olay **incelemeye değer, henüz doğrulanmamış** olarak kaydedilir.

**Kanıtı koru.** Süreçler ve bağlantılar zamanla değişir, bellek içeriği yeniden başlatmada kaybolabilir. Müdahale ekibi toplama ve izolasyon sırasını olayın yayılma riski ve veri kaybını birlikte değerlendirerek belirler. Çalışma kopyasını özgün kanıttan ayrı tut ve toplama zamanı, araç, kapsam ve dosya özetini kaydet. Dosya özeti, kaydın toplamadan bu yana değişip değişmediğini denetlemeye yarar. Kaydın kaynakta doğru üretildiği ayrı bir sorudur. [NIST SP 800-86, böl. 3.2 ve 5.2](https://csrc.nist.gov/pubs/sp/800/86/final)

### English

**What does each source establish when you suspect a rootkit?**

| Source or control | Evidence it provides | Scope limit |
| --- | --- | --- |
| Central logs | Place events previously recorded by a host on a timeline. | Gaps remain if an event was never emitted or delivered. Ingestion time can differ from event time. [NIST SP 800-86, ch. 5 and 7](https://csrc.nist.gov/pubs/sp/800/86/final) |
| Kernel module signatures | When enforcement is active, the kernel verifies loaded modules against configured trust keys. | A valid signature alone gives no assurance about behavior. This control covers the module loading path. [Linux module signing documentation](https://docs.kernel.org/admin-guide/module-signing.html) |
| IMA measurement and appraisal | Measurement logs files covered by policy. Appraisal can deny access after a failed signature or digest check. | Interpretation requires knowing which files and triggering events the policy covers. [Linux IMA concepts](https://ima-doc.readthedocs.io/en/latest/ima-concepts.html) |
| dm-verity | Verifies data read from a read-only block device against a hash tree. | Protection depends on a trusted root digest and applies to the verified device. A separate writable volume is outside that scope. [Linux dm-verity documentation](https://docs.kernel.org/admin-guide/device-mapper/verity.html) |

**Case, the first 15 minutes.** A central log records a service startup on fictional host A at 21:04:08. The local process snapshot at 21:04:10 omits it. A network record at 21:04:11 shows a connection from the same host and contains no PID. Start with three hypotheses: the service exited quickly, the snapshot covered a container, or the local view was unreliable. Write down a follow-up observation for each. For example, look for a service exit event and verify the snapshot’s PID namespace. Attributing the connection to the service requires a separate correlation record. At this stage the case is **worth investigating and still unconfirmed**.

**Preserve the evidence.** Processes and connections change over time, and a reboot can erase memory evidence. The response team chooses the order of collection and isolation based on the risks of spread and data loss. Keep working copies separate from originals and record the acquisition time, tool, scope, and file digest. The digest can reveal changes after acquisition. The accuracy of the original source needs its own assessment. [NIST SP 800-86, sec. 3.2 and 5.2](https://csrc.nist.gov/pubs/sp/800/86/final)

## Altı vakalık alıştırma / Six-case workshop

~~~sh
python3 workshop.py
python3 workshop.py --answers match match match match match match
python3 -m unittest test_workshop
~~~

İlk komut yalnızca kurgu kayıtları gösterir. İkinci komuttaki deneme yanıtlarını değiştir. Önce kaynak, zaman ve kapsamı incele. Aynı PID farklı başlangıçlarla görünüyorsa `pid` etiketini de ekle. Birden çok etiket için `+` kullan.

Choose `match` or `difference` only for independent observations with matching scope and time. Otherwise mark the applicable limitations with `time`, `scope` or `source`. Add `pid` for reused identifiers in the same scope. Use `--lang en` with your answers to review missed and extra labels. The exercise cannot establish compromise.
