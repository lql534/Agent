package com.gzu.mcpai.service;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.gzu.mcpai.model.FieldInfo;
import com.gzu.mcpai.model.TableInfo;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;
import java.util.Map;

@Service
public class TableRAGService {

    private static final Logger log = LoggerFactory.getLogger(TableRAGService.class);
    private final WebClient pythonAiClient;
    private final ObjectMapper objectMapper;

    public TableRAGService(WebClient pythonAiClient, ObjectMapper objectMapper) {
        this.pythonAiClient = pythonAiClient;
        this.objectMapper = objectMapper;
    }

    public List<TableInfo> retrieveTables(String query) {
        try {
            Map<String, Object> requestBody = Map.of("query", query);

            String response = pythonAiClient.post()
                    .uri("/api/table-rag/retrieve-tables")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<List<TableInfo>>() {});
        } catch (Exception e) {
            log.error("TableRAG table retrieval failed", e);
            return List.of();
        }
    }

    public List<FieldInfo> retrieveFields(String query, List<TableInfo> tables) {
        try {
            Map<String, Object> requestBody = Map.of(
                    "query", query,
                    "tables", tables
            );

            String response = pythonAiClient.post()
                    .uri("/api/table-rag/retrieve-fields")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<List<FieldInfo>>() {});
        } catch (Exception e) {
            log.error("TableRAG field retrieval failed", e);
            return List.of();
        }
    }

    public Map<String, Object> retrieveAll(String query) {
        try {
            Map<String, Object> requestBody = Map.of("query", query);

            String response = pythonAiClient.post()
                    .uri("/api/table-rag/retrieve-all")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, new TypeReference<Map<String, Object>>() {});
        } catch (Exception e) {
            log.error("TableRAG full retrieval failed", e);
            return Map.of("tables", List.of(), "fields", List.of());
        }
    }
}