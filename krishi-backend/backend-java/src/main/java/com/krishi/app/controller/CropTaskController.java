package com.krishi.app.controller;

import java.util.List;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.krishi.app.dto.task.CropTaskResponseDTO;
import com.krishi.app.service.task.CropTaskService;

@RestController
@RequestMapping("/api/tasks")
public class CropTaskController {

    private final CropTaskService cropTaskService;

    public CropTaskController(CropTaskService cropTaskService) {
        this.cropTaskService = cropTaskService;
    }

    @GetMapping("/crop/{cropId}")
    public ResponseEntity<List<CropTaskResponseDTO>> getTasksByCrop(
            @PathVariable("cropId") Long cropId) {

        return ResponseEntity.ok(
                cropTaskService.getTasksByCrop(cropId));
    }

    @PutMapping("/{taskId}/complete")
    public ResponseEntity<Void> markCompleted(
            @PathVariable("taskId") Long taskId) {

        cropTaskService.markCompleted(taskId);
        return ResponseEntity.ok().build();
    }
}