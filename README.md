# onboarding-todo-server-week5

SSCCOps Maintainer Onboarding 5회차(Framework Migration)를 시작할 때 쓰는 서버 코드입니다.
4회차까지 완성한 FastAPI 서버이고, 5회차에서 이 코드를 Spring Boot로 옮깁니다.
화면은 [onboarding-todo-web-week5](https://github.com/bell-person-ii/onboarding-todo-web-week5)에 있습니다.

## 들어 있는 것

- TODO 목록, 등록, 수정, 완료, 삭제 API
- 4회차에서 추가한 마감일(`due_date`)과 우선순위(`priority`)
- Router, Service, Repository로 나눈 구조와 pytest 테스트
- Dockerfile, GitHub Actions(`ci-cd.yml`)
- `AGENTS.md`, `backend-feature` Skill
- `contract/`: 5회차에서 쓸 API 계약 테스트

## 시작하기

1. 이 페이지 위쪽의 **Use this template → Create a new repository**를 누릅니다.
2. 이름은 `onboarding-todo-server`로 합니다. 이미 있는 이름이면 다른 이름을 써도 됩니다.
3. 만든 Repository를 내려받아 실행합니다. Python 3.12 이상이 필요합니다.

```bash
git clone https://github.com/<내 아이디>/onboarding-todo-server.git
cd onboarding-todo-server

python3 -m venv .venv               # Windows: python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

pytest                              # 전부 통과하는지 확인
uvicorn app.main:app --port 8000    # http://localhost:8000/docs
```

`DATABASE_URL`을 정하지 않으면 로컬 파일 `todo.db`(SQLite)를 씁니다.

## 배포하기

템플릿으로 만든 Repository에는 코드만 복사됩니다. 아래 설정은 직접 넣어야 합니다.

| 어디에 | 이름 | 값 |
|---|---|---|
| GitHub Secrets | `RENDER_DEPLOY_HOOK` | Render 서비스의 Deploy Hook 주소 |
| GitHub Variables | `API_URL` | Render 서비스 주소 |
| Render 환경변수 | `DATABASE_URL` | Supabase 연결 주소 |
| Render 환경변수 | `ALLOWED_ORIGINS` | 화면을 배포한 주소 |

- `RENDER_DEPLOY_HOOK`을 넣기 전에는 Actions의 `deploy`가 실패합니다. `test`와 `build`가 통과했다면 코드는 정상입니다.
- `main` 보호 규칙도 복사되지 않으니 다시 설정하세요.
- Render와 Supabase를 처음 설정한다면 [3회차 안내](https://github.com/sscc-lab/onboarding-todo-server)를 참고하세요.

예전 회차에서 쓰던 Supabase DB를 그대로 연결한다면 배포하기 전에 SQL Editor에서 아래 문을 실행하세요. 열이 없으면 `GET /todos`가 500을 반환합니다. 새 DB라면 서버가 시작할 때 테이블을 만들기 때문에 필요 없습니다.

```sql
ALTER TABLE todo ADD COLUMN IF NOT EXISTS due_date DATE;
ALTER TABLE todo ADD COLUMN IF NOT EXISTS priority VARCHAR(10) NOT NULL DEFAULT 'normal';
```

## 5회차 실습에서 쓰는 것

### 1단계: 계약 테스트

`contract/` 폴더를 씁니다. 이미 만들어 둔 자신의 server로 실습한다면 이 폴더를 그대로 복사하세요. 실행 방법은 [contract/README.md](contract/README.md)에 있습니다.

### 2단계: build.gradle

start.spring.io에서는 이제 Spring Boot 4.x만 고를 수 있습니다. 4.0.x로 받은 다음 `build.gradle`의 내용을 아래로 바꾸면 SSCCOps와 같은 3.5.9가 됩니다. 나머지 파일은 받은 그대로 씁니다.

```groovy
plugins {
    id 'java'
    id 'org.springframework.boot' version '3.5.9'
    id 'io.spring.dependency-management' version '1.1.7'
}

group = 'com.sscc'
version = '0.0.1-SNAPSHOT'

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(17)
    }
}

repositories {
    mavenCentral()
}

dependencies {
    implementation 'org.springframework.boot:spring-boot-starter-web'
    implementation 'org.springframework.boot:spring-boot-starter-data-jpa'
    implementation 'org.springframework.boot:spring-boot-starter-validation'
    runtimeOnly 'org.postgresql:postgresql'
    runtimeOnly 'com.h2database:h2'
    testImplementation 'org.springframework.boot:spring-boot-starter-test'
    testRuntimeOnly 'org.junit.platform:junit-platform-launcher'
}

// 실행용 jar(bootJar) 하나만 만든다
tasks.named('jar') {
    enabled = false
}

tasks.named('test') {
    useJUnitPlatform()
}
```
