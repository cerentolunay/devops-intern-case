# INTERN.md — DevOps Intern Case Study

## 1. Overview

In this case study, the goal was to run and validate the microservice architecture described in the README file in a local environment, verify inter-service communication, and ensure that the LLM integration works as expected.

Throughout the process, my main focus was to observe **how the given architecture behaves in practice**, resolve DevOps-related issues encountered during setup, and analyze the system’s runtime behavior in a controlled environment.

---

## 2. Understanding and Applying the Given Architecture

The case provided a predefined architecture consisting of the following services:

- **Schema Server**
- **Values Server**
- **Bot Server**
- **Ollama (LLM Runtime)**

The responsibilities of these services were clearly defined in the README. My task at this stage was not to redesign the system, but to implement the given architecture faithfully and ensure that all services run together correctly using Docker Compose.

During this process, I gained a clearer understanding of why schema and values are separated, especially in terms of keeping LLM outputs constrained and verifiable.

---

## 3. Verifying the Inter-Service Flow

Based on the flow described in the README, I brought up the system and verified that the following steps worked correctly in practice:

- The bot-server fetches the relevant JSON Schema from the schema-server  
- The bot-server retrieves configuration values from the values-server  
- This combined information is sent to the LLM  
- The generated output is validated against the JSON Schema  

While testing this flow, receiving **422 Unprocessable Entity** responses for invalid payloads confirmed that the validation layer was functioning as intended.

---

## 4. System Flow and Service Communication

### 4.1 Service Startup Order

When Docker Compose is executed, the system starts in the following order:

1. A Docker network is created and all services join the same network  
2. Schema Server and Values Server start (both are stateless services)  
3. The Ollama service starts and automatically pulls the `llama3.1:8b` model on the first run  
4. The Bot Server starts and becomes ready to communicate with the other services  

### 4.2 Runtime Request Flow
```

User
│
│ POST /message
▼
Bot Server
│
├── GET /{app_name} ──▶ Schema Server
│
├── GET /{app_name} ──▶ Values Server
│
▼
Ollama (LLM)
│
│ JSON Output
▼
Schema Validation
│
▼
Response to User 
```

With this structure, the Bot Server acts as the single entry point, while the schema and values services remain isolated and reusable components.

---

## 5. Challenges Encountered During Docker and Orchestration

### 5.1 Docker Network and Service Resolution

During the initial setup, I encountered issues where microservices could not correctly resolve each other within the Docker network. This helped reinforce the importance of using Docker Compose service names instead of `localhost` for inter-service communication.

---

### 5.2 Ollama Model Initialization Behavior

When the Ollama container starts for the first time, it automatically downloads the `llama3.1:8b` model. This caused noticeable delays during the initial `docker compose up` and initially appeared as if the system was stalled.

After inspecting the logs, I confirmed that this was expected behavior rather than a failure. Once the model download completed, the system ran stably.

---

### 5.3 Windows Path Issues and Empty `app.py` Problem

One of the most critical issues I encountered was that the `app.py` file inside the container was copied as **0 bytes**, even though the file contained valid code on the host machine.

As a result:

- Uvicorn failed to load the application  
- The services entered a continuous restart loop  

To debug this, I entered the running containers and manually checked file sizes and contents. I identified the issue as a Windows filesystem and Docker build context problem.

**Solution applied:**

- Fully removed existing Docker images  
- Rebuilt the services using `docker compose build --no-cache`  
- Verified that the `COPY` steps in the Dockerfile targeted the correct directories  

After these steps, the files were correctly copied into the containers and the services started reliably.

---

## 6. Observations on LLM and Model Selection

Since the case suggested using Ollama, I worked with the **Llama 3.1 8B** model in a local setup.

During testing, I observed that:

- The 8B parameter size runs stably on local hardware  
- The model generally follows system prompts consistently  
- When combined with JSON Schema validation, the risk of uncontrolled outputs is significantly reduced  

This reinforced the importance of pairing LLMs with strong validation layers.

---

## 7. Observing Validation Behavior

Validation implemented using FastAPI and Pydantic was actively tested throughout the case.

In particular:

- Requests with incorrect payload structures returned 422 errors  
- Schema-incompatible outputs were rejected by the system  

Although these responses may initially look like errors, they demonstrate that the system is protected against invalid or unexpected inputs.

---

## 8. Key Learnings and Takeaways

Through this case study, I gained practical experience in:

- Debugging microservices in a Docker Compose environment  
- Understanding the role of validation in LLM-based systems  
- Recognizing that “working” is not sufficient without reliability and correctness  

Implementing the given architecture helped bridge the gap between theoretical concepts and real-world system behavior.

---

## 9. Conclusion

This case study allowed me to not only run a distributed system, but also to understand how a predefined architecture behaves under real conditions. By debugging issues, validating service interactions, and analyzing runtime behavior, I gained valuable insight into practical DevOps workflows and system reliability.


---

## Appendix: README Requirement Coverage

The following table summarizes how this document addresses the documentation requirements stated in the README:

- **Design decisions (LLM choice, trade-offs):**  
  Addressed in Sections 6 and 8.

- **System implementation and structure:**  
  Addressed in Sections 2 and 4.

- **Inter-service communication:**  
  Addressed in Sections 3 and 4.

- **End-to-end request flow:**  
  Addressed in Sections 3 and 4, including the runtime flow diagram.

- **Reasoning and trade-offs:**  
  Addressed throughout Sections 5, 6, and 8.

This section is provided to clarify alignment with the README expectations.

------------------------------------------------------------------------------------------------------------



# INTERN.md — DevOps Intern Case Study

## 1. Overview

Bu case çalışmasında, README dosyasında tanımlanan mikroservis mimarisi temel alınarak sistemin yerel ortamda ayağa kaldırılması, servisler arası iletişimin doğrulanması ve LLM entegrasyonunun çalışır hâle getirilmesi hedeflenmiştir.

Çalışma sürecinde odaklandığım ana konu, verilen mimarinin **nasıl çalıştığını pratikte gözlemlemek**, karşılaşılan DevOps problemlerini çözmek ve sistemin davranışını doğru şekilde analiz etmek olmuştur.

---

## 2. Verilen Mimariyi Anlama ve Uygulama

Case kapsamında bana hazır olarak verilen yapı aşağıdaki servislerden oluşmaktadır:

- **Schema Server**
- **Values Server**
- **Bot Server**
- **Ollama (LLM Runtime)**

Bu servislerin sorumlulukları README içerisinde açıkça tanımlanmıştı. Benim bu aşamadaki görevim, bu mimariyi birebir uygulamak ve servislerin Docker Compose ortamında birlikte ve uyumlu şekilde çalışmasını sağlamaktı.

Özellikle schema ve values ayrımının, LLM çıktılarının kontrol altında tutulması açısından önemli bir tasarım kararı olduğunu bu süreçte daha net şekilde kavradım.

---

## 3. Servisler Arası Akışı Çalıştırma

README’de tanımlanan akış temel alınarak sistem ayağa kaldırılmış ve aşağıdaki adımların pratikte doğru çalıştığı doğrulanmıştır:

- Bot-server’ın schema-server’dan ilgili JSON Schema’yı alması  
- Values-server’dan mevcut konfigürasyon değerlerinin çekilmesi  
- Bu bilgilerin LLM’e iletilmesi  
- Dönen çıktının JSON Schema doğrulamasından geçmesi  

Bu akışı test ederken özellikle hatalı payload’ların **422 Unprocessable Entity** hatası ile reddedilmesi, validation mekanizmasının doğru şekilde çalıştığını göstermiştir.

---

## 4. Sistem Akışı ve Servis İletişimi

### 4.1 Servislerin Ayağa Kalkma Sırası

Docker Compose çalıştırıldığında sistem aşağıdaki sırayla ayağa kalkmaktadır:

1. Docker ağı oluşturulur ve tüm servisler aynı network’e dahil edilir  
2. Schema Server ve Values Server ayağa kalkar (stateless servisler)  
3. Ollama servisi başlatılır ve ilk çalıştırmada `llama3.1:8b` modeli otomatik olarak indirilir  
4. Bot Server ayağa kalkar ve diğer servislerle iletişime geçmeye hazır hâle gelir  

### 4.2 Runtime Request Akışı
```
User
│
│ POST /message
▼
Bot Server
│
├── GET /{app_name} ──▶ Schema Server
│
├── GET /{app_name} ──▶ Values Server
│
▼
Ollama (LLM)
│
│ JSON Output
▼
Schema Validation
│
▼
Response to User
```

Bu yapı sayesinde Bot Server sistemin tek giriş noktası olurken, schema ve values servisleri izole ve yeniden kullanılabilir kalmaktadır.

---

## 5. Docker ve Orkestrasyon Sürecinde Karşılaştığım Zorluklar

### 5.1 Docker Network ve Servis Resolution

Sistemi ayağa kaldırırken mikroservislerin Docker ağı içinde birbirini doğru şekilde resolve edemediği durumlarla karşılaştım. Bu süreçte servislerin `localhost` yerine Docker Compose servis isimleri üzerinden haberleşmesi gerektiğini pratikte doğrulamam gerekti.

---

### 5.2 Ollama Modelinin İlk Başlatma Davranışı

Ollama konteyneri ilk ayağa kalktığında `llama3.1:8b` modelini otomatik olarak indirmektedir. Bu durum ilk `docker compose up` sırasında gecikmeye neden oldu ve başlangıçta sistemin takılmış gibi görünmesine yol açtı.

Logları incelediğimde bunun bir hata değil, beklenen bir davranış olduğunu fark ettim. Model indirildikten sonra sistem stabil şekilde çalışmaya başladı.

---

### 5.3 Windows Path ve Boş `app.py` Problemi

Geliştirme sürecinde karşılaştığım en kritik problemlerden biri, container içindeki `app.py` dosyasının **0 byte** olarak kopyalanmasıydı.

Host makinede dosya dolu olmasına rağmen container içinde boş görünmesi nedeniyle:

- Uvicorn uygulamayı yükleyemedi  
- Servisler sürekli restart döngüsüne girdi  

Bu problemi debug ederken container içine girerek dosya boyutlarını ve içeriklerini doğrudan kontrol ettim. Sorunun Windows dosya sistemi ve build context kaynaklı olduğunu fark ettim.

**Uyguladığım çözüm:**

- Docker image’larını tamamen temizledim  
- `docker compose build --no-cache` ile cache’siz rebuild aldım  
- COPY adımlarının doğru dizinleri hedeflediğini doğruladım  

Bu işlemden sonra dosyaların container içine doğru şekilde kopyalandığını teyit ettim ve servisler stabil hâle geldi.

---

## 6. LLM ve Model Seçimi Üzerine Gözlemler

Case kapsamında Ollama kullanımı önerildiği için, yerel ortamda **Llama 3.1 8B** modeli ile çalıştım.

Bu süreçte şu gözlemleri yaptım:

- 8B parametre boyutu, yerel donanımda stabil şekilde çalışmaktadır  
- Sistem prompt’larına büyük ölçüde sadık kalmaktadır  
- JSON Schema ile birlikte kullanıldığında kontrolsüz çıktı riski ciddi şekilde azalmaktadır  

Bu deneyim, LLM’lerin tek başına değil; mutlaka bir doğrulama katmanı ile birlikte kullanılmasının önemini göstermiştir.

---

## 7. Validation Davranışlarını Gözlemleme

FastAPI ve Pydantic üzerinden yapılan validation, case boyunca aktif olarak test ettiğim bir konu oldu.

Özellikle:

- Yanlış formatta gönderilen isteklerin 422 ile reddedilmesi  
- Schema’ya uymayan yapıların sistem tarafından kabul edilmemesi  

ilk bakışta hata gibi görünse de, sistemin doğru şekilde korunduğunu gösteren davranışlardı.

---

## 8. Öğrendiklerim ve Çıkardığım Sonuçlar

Bu case sayesinde:

- Docker Compose ortamında mikroservis debug etme  
- LLM entegrasyonlarında validation’ın kritik önemi  
- “Çalışıyor” demenin production için yeterli olmadığı  

gibi konularda pratik deneyim kazandım.

Verilen mimariyi birebir uygulamak, teorik bilgiyi pratiğe dökmek açısından benim için oldukça öğretici oldu.

---

## 9. Sonuç

Bu çalışma, bana yalnızca bir sistemi ayağa kaldırmayı değil; verilen bir mimariyi anlayarak, karşılaşılan sorunları çözerek ve sistem davranışını analiz ederek ilerlemenin önemini gösterdi. Özellikle DevOps tarafında küçük görünen detayların sistemi tamamen çalışamaz hâle getirebildiğini birebir deneyimlemiş oldum.
