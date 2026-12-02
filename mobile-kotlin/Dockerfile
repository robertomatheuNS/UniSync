FROM eclipse-temurin:25-jdk-jammy

ENV ANDROID_HOME=/opt/android-sdk
RUN apt-get update && apt-get install -y --no-install-recommends curl unzip \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://dl.google.com/android/repository/commandlinetools-linux-15859902_latest.zip -o /tmp/tools.zip \
    && echo "4e4c464f145a7512b57d088ac6c278c03c9eea610886b35a5e0804e74eedf583  /tmp/tools.zip" | sha256sum -c - \
    && unzip -q /tmp/tools.zip -d "$ANDROID_HOME/cmdline-tools" \
    && mv "$ANDROID_HOME/cmdline-tools/cmdline-tools" "$ANDROID_HOME/cmdline-tools/latest" \
    && rm /tmp/tools.zip

ENV PATH="/opt/android-sdk/cmdline-tools/latest/bin:${PATH}"
RUN yes | sdkmanager --licenses >/dev/null \
    && sdkmanager "platforms;android-37.0" "build-tools;36.0.0"

WORKDIR /app
COPY . .
RUN chmod +x gradlew
CMD ["sh", "-ec", "mkdir -p /root/.android && cp /debug.keystore /root/.android/debug.keystore && ./gradlew --no-daemon :app:assembleDebug -Punisync.authUrl=http://127.0.0.1:5041 -Punisync.apiUrl=http://127.0.0.1:8000 && cp app/build/outputs/apk/debug/app-debug.apk /output/app-debug.apk"]
