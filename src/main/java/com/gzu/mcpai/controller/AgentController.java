package com.gzu.mcpai.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/agent")
public class AgentController {

    @GetMapping("/modes")
    public ResponseEntity<Map<String, Object>> getAvailableModes() {
        return ResponseEntity.ok(Map.of(
                "modes", new String[]{"react", "plan_executor"},
                "descriptions", Map.of(
                        "react", "ReAct模式: think/act循环，逐步推理执行",
                        "plan_executor", "Plan&Executor模式: 先生成计划再逐步执行，支持动态更新"
                )
        ));
    }

    @PostMapping("/mode")
    public ResponseEntity<Map<String, Object>> setMode(@RequestBody Map<String, String> request) {
        String mode = request.getOrDefault("mode", "react");
        return ResponseEntity.ok(Map.of(
                "success", true,
                "mode", mode,
                "message", "Agent模式已切换为: " + mode
        ));
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> health() {
        return ResponseEntity.ok(Map.of(
                "status", "UP",
                "service", "Agent Orchestration Service"
        ));
    }
}