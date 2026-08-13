package com.gzu.mcpai.controller;

import com.gzu.mcpai.model.AgentRequest;
import com.gzu.mcpai.service.AgentOrchestrationService;
import com.gzu.mcpai.service.SseEmitterService;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.util.UUID;

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    private final AgentOrchestrationService agentOrchestrationService;
    private final SseEmitterService sseEmitterService;

    public ChatController(AgentOrchestrationService agentOrchestrationService,
                          SseEmitterService sseEmitterService) {
        this.agentOrchestrationService = agentOrchestrationService;
        this.sseEmitterService = sseEmitterService;
    }

    @PostMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter chatStream(@RequestBody AgentRequest request) {
        String sessionId = request.getSessionId() != null
                ? request.getSessionId()
                : UUID.randomUUID().toString();
        request.setSessionId(sessionId);

        SseEmitter emitter = sseEmitterService.createEmitter(sessionId);

        String mode = request.getMode() != null ? request.getMode().toLowerCase() : "react";
        if ("plan_executor".equals(mode) || "plan-executor".equals(mode)) {
            agentOrchestrationService.executePlanExecutor(request);
        } else {
            agentOrchestrationService.executeReAct(request);
        }

        return emitter;
    }
}