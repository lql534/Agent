package com.gzu.mcpai.service;

import com.gzu.mcpai.model.SseEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.IOException;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class SseEmitterService {

    private static final Logger log = LoggerFactory.getLogger(SseEmitterService.class);
    private final Map<String, SseEmitter> emitters = new ConcurrentHashMap<>();

    public SseEmitter createEmitter(String sessionId) {
        SseEmitter emitter = new SseEmitter(300000L);
        emitters.put(sessionId, emitter);

        emitter.onCompletion(() -> {
            log.info("SSE session completed: {}", sessionId);
            emitters.remove(sessionId);
        });
        emitter.onTimeout(() -> {
            log.info("SSE session timeout: {}", sessionId);
            emitters.remove(sessionId);
        });
        emitter.onError(throwable -> {
            log.error("SSE session error: {}", sessionId, throwable);
            emitters.remove(sessionId);
        });

        return emitter;
    }

    public void sendEvent(String sessionId, SseEvent event) {
        SseEmitter emitter = emitters.get(sessionId);
        if (emitter != null) {
            try {
                emitter.send(SseEmitter.event()
                        .name(event.getEventType())
                        .data(event));
            } catch (IOException e) {
                log.error("Failed to send SSE event for session: {}", sessionId, e);
                emitters.remove(sessionId);
            }
        }
    }

    public void sendEvent(String sessionId, String eventType, String data) {
        SseEmitter emitter = emitters.get(sessionId);
        if (emitter != null) {
            try {
                emitter.send(SseEmitter.event()
                        .name(eventType)
                        .data(data));
            } catch (IOException e) {
                log.error("Failed to send SSE event for session: {}", sessionId, e);
                emitters.remove(sessionId);
            }
        }
    }

    public void complete(String sessionId) {
        SseEmitter emitter = emitters.get(sessionId);
        if (emitter != null) {
            try {
                emitter.send(SseEmitter.event()
                        .name("DONE")
                        .data("completed"));
                emitter.complete();
            } catch (IOException e) {
                log.error("Failed to complete SSE for session: {}", sessionId, e);
            } finally {
                emitters.remove(sessionId);
            }
        }
    }

    public void sendError(String sessionId, String error) {
        SseEmitter emitter = emitters.get(sessionId);
        if (emitter != null) {
            try {
                emitter.send(SseEmitter.event()
                        .name("ERROR")
                        .data(error));
            } catch (IOException e) {
                log.error("Failed to send error event for session: {}", sessionId, e);
            }
        }
    }
}