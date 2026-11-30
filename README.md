# Görünmeyen Süreç / The Missing Process

**Yalnızca eğitim amaçlıdır. / For educational purposes only.**

[Türkçe](#türkçe) · [English](#english) · [Python örneği / Python example](#python)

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
