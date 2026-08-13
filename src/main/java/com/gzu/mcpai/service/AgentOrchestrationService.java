package com.gzu.mcpai.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.gzu.mcpai.model.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;

@Service
public class AgentOrchestrationService {

    private static final Logger log = LoggerFactory.getLogger(AgentOrchestrationService.class);

    private final SseEmitterService sseEmitterService;
    private final TableRAGService tableRAGService;
    private final NL2SQLService nl2SQLService;
    private final AnalysisService analysisService;
    private final WebClient pythonAiClient;
    private final ObjectMapper objectMapper;
    private final Executor sseExecutor;

    @Value("${agent.react.max-iterations}")
    private int maxIterations;

    @Value("${agent.plan-executor.max-plan-steps}")
    private int maxPlanSteps;

    public AgentOrchestrationService(SseEmitterService sseEmitterService,
                                     TableRAGService tableRAGService,
                                     NL2SQLService nl2SQLService,
                                     AnalysisService analysisService,
                                     WebClient pythonAiClient,
                                     ObjectMapper objectMapper,
                                     @Qualifier("sseExecutor") Executor sseExecutor) {
        this.sseEmitterService = sseEmitterService;
        this.tableRAGService = tableRAGService;
        this.nl2SQLService = nl2SQLService;
        this.analysisService = analysisService;
        this.pythonAiClient = pythonAiClient;
        this.objectMapper = objectMapper;
        this.sseExecutor = sseExecutor;
    }

    public void executeReAct(AgentRequest request) {
        String sessionId = request.getSessionId();
        CompletableFuture.runAsync(() -> {
            try {
                sseEmitterService.sendEvent(sessionId, SseEvent.EventType.THINKING.name(),
                        "开始分析用户问题: " + request.getQuery());

                String query = request.getQuery();
                List<Map<String, Object>> executionSteps = new ArrayList<>();

                for (int i = 0; i < maxIterations; i++) {
                    Map<String, String> thinkResult = think(query, executionSteps);
                    String thought = thinkResult.get("thought");
                    String action = thinkResult.get("action");

                    sseEmitterService.sendEvent(sessionId, SseEvent.EventType.THINKING.name(),
                            "思考: " + thought);

                    if ("FINISH".equals(action)) {
                        String finalAnswer = thinkResult.get("answer");
                        sseEmitterService.sendEvent(sessionId, SseEvent.EventType.RESULT.name(),
                                finalAnswer);
                        break;
                    }

                    sseEmitterService.sendEvent(sessionId, SseEvent.EventType.ACTING.name(),
                            "执行: " + action);

                    Map<String, Object> observation = act(action, query);
                    executionSteps.add(Map.of(
                            "step", i + 1,
                            "thought", thought,
                            "action", action,
                            "observation", observation
                    ));

                    sseEmitterService.sendEvent(sessionId, SseEvent.EventType.STEP.name(),
                            "步骤 " + (i + 1) + " 完成: " + action);
                }

                sseEmitterService.complete(sessionId);
            } catch (Exception e) {
                log.error("ReAct execution failed for session: {}", sessionId, e);
                sseEmitterService.sendError(sessionId, "执行失败: " + e.getMessage());
            }
        }, sseExecutor);
    }

    public void executePlanExecutor(AgentRequest request) {
        String sessionId = request.getSessionId();
        CompletableFuture.runAsync(() -> {
            try {
                sseEmitterService.sendEvent(sessionId, SseEvent.EventType.PLAN.name(),
                        "正在生成执行计划...");

                List<String> plan = generatePlan(request.getQuery());
                sseEmitterService.sendEvent(sessionId, SseEvent.EventType.PLAN.name(),
                        "执行计划: " + String.join(" → ", plan));

                List<String> remainingPlan = new ArrayList<>(plan);
                List<Map<String, Object>> stepResults = new ArrayList<>();

                while (!remainingPlan.isEmpty() && stepResults.size() < maxPlanSteps) {
                    String currentStep = remainingPlan.remove(0);
                    sseEmitterService.sendEvent(sessionId, SseEvent.EventType.STEP.name(),
                            "执行步骤: " + currentStep);

                    Map<String, Object> stepResult = executePlanStep(currentStep, request.getQuery(), stepResults);
                    stepResults.add(Map.of("step", currentStep, "result", stepResult));

                    List<String> updatedPlan = evaluateAndUpdatePlan(request.getQuery(), remainingPlan, stepResults);
                    if (!updatedPlan.equals(remainingPlan)) {
                        remainingPlan = updatedPlan;
                        sseEmitterService.sendEvent(sessionId, SseEvent.EventType.PLAN.name(),
                                "更新计划: " + String.join(" → ", remainingPlan));
                    }
                }

                sseEmitterService.sendEvent(sessionId, SseEvent.EventType.RESULT.name(),
                        "执行完成，共 " + stepResults.size() + " 个步骤");
                sseEmitterService.complete(sessionId);
            } catch (Exception e) {
                log.error("PlanExecutor execution failed for session: {}", sessionId, e);
                sseEmitterService.sendError(sessionId, "执行失败: " + e.getMessage());
            }
        }, sseExecutor);
    }

    private Map<String, String> think(String query, List<Map<String, Object>> history) {
        try {
            Map<String, Object> requestBody = Map.of(
                    "query", query,
                    "history", history,
                    "mode", "react"
            );

            String response = pythonAiClient.post()
                    .uri("/api/agent/think")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            return objectMapper.readValue(response, Map.class);
        } catch (Exception e) {
            log.error("Think phase failed", e);
            return Map.of("thought", "无法完成思考", "action", "FINISH", "answer", "抱歉，处理请求时出错");
        }
    }

    private Map<String, Object> act(String action, String query) {
        return switch (action.toUpperCase()) {
            case "TABLE_RAG" -> {
                Map<String, Object> ragResult = tableRAGService.retrieveAll(query);
                yield Map.of("type", "TABLE_RAG", "data", ragResult);
            }
            case "NL2SQL" -> {
                List<TableInfo> tables = tableRAGService.retrieveTables(query);
                List<FieldInfo> fields = tableRAGService.retrieveFields(query, tables);
                SqlResult sqlResult = nl2SQLService.executeNL2SQL(query, tables, fields);
                yield Map.of("type", "NL2SQL", "sql", sqlResult.getSql(), "data", sqlResult.getData());
            }
            case "ANALYSIS" -> {
                Map<String, Object> analysisResult = analysisService.trendAnalysis(query, "", "");
                yield Map.of("type", "ANALYSIS", "data", analysisResult);
            }
            default -> Map.of("type", "UNKNOWN", "message", "未知操作: " + action);
        };
    }

    private List<String> generatePlan(String query) {
        try {
            Map<String, Object> requestBody = Map.of("query", query);

            String response = pythonAiClient.post()
                    .uri("/api/agent/generate-plan")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            Map<String, Object> result = objectMapper.readValue(response, Map.class);
            return (List<String>) result.getOrDefault("plan", List.of("TABLE_RAG", "NL2SQL"));
        } catch (Exception e) {
            log.error("Plan generation failed", e);
            return List.of("TABLE_RAG", "NL2SQL");
        }
    }

    private Map<String, Object> executePlanStep(String step, String query, List<Map<String, Object>> previousResults) {
        return switch (step.toUpperCase()) {
            case "TABLE_RAG" -> {
                Map<String, Object> ragResult = tableRAGService.retrieveAll(query);
                yield Map.of("type", "TABLE_RAG", "data", ragResult);
            }
            case "NL2SQL" -> {
                List<TableInfo> tables = tableRAGService.retrieveTables(query);
                List<FieldInfo> fields = tableRAGService.retrieveFields(query, tables);
                SqlResult sqlResult = nl2SQLService.executeNL2SQL(query, tables, fields);
                yield Map.of("type", "NL2SQL", "sql", sqlResult.getSql(), "data", sqlResult.getData());
            }
            case "ANALYSIS" -> {
                Map<String, Object> analysisResult = analysisService.trendAnalysis(query, "", "");
                yield Map.of("type", "ANALYSIS", "data", analysisResult);
            }
            default -> Map.of("type", "UNKNOWN", "step", step);
        };
    }

    private List<String> evaluateAndUpdatePlan(String query, List<String> currentPlan,
                                                List<Map<String, Object>> stepResults) {
        try {
            Map<String, Object> requestBody = Map.of(
                    "query", query,
                    "current_plan", currentPlan,
                    "step_results", stepResults
            );

            String response = pythonAiClient.post()
                    .uri("/api/agent/evaluate-plan")
                    .bodyValue(requestBody)
                    .retrieve()
                    .bodyToMono(String.class)
                    .block();

            Map<String, Object> result = objectMapper.readValue(response, Map.class);
            return (List<String>) result.getOrDefault("updated_plan", currentPlan);
        } catch (Exception e) {
            log.error("Plan evaluation failed", e);
            return currentPlan;
        }
    }
}