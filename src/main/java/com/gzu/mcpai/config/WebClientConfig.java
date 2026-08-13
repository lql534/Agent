package com.gzu.mcpai.config;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.reactive.ReactorClientHttpConnector;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.netty.http.client.HttpClient;

import java.time.Duration;

@Configuration
public class WebClientConfig {

    @Value("${ai-service.python.base-url}")
    private String pythonBaseUrl;

    @Value("${ai-service.python.connect-timeout}")
    private Duration connectTimeout;

    @Value("${ai-service.python.read-timeout}")
    private Duration readTimeout;

    @Bean
    public WebClient pythonAiClient() {
        HttpClient httpClient = HttpClient.create()
                .responseTimeout(readTimeout);

        return WebClient.builder()
                .baseUrl(pythonBaseUrl)
                .clientConnector(new ReactorClientHttpConnector(httpClient))
                .build();
    }
}