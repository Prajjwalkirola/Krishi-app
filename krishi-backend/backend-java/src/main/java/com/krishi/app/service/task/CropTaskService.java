package com.krishi.app.service.task;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.krishi.app.dto.task.CropTaskResponseDTO;
import com.krishi.app.exception.ResourceNotFoundException;
import com.krishi.app.model.CropTask;
import com.krishi.app.repository.CropTaskRepository;

@Service
@Transactional
public class CropTaskService {

    private final CropTaskRepository cropTaskRepository;

    public CropTaskService(CropTaskRepository cropTaskRepository) {
        this.cropTaskRepository = cropTaskRepository;
    }

    public List<CropTaskResponseDTO> getTasksByCrop(Long cropId) {

        return cropTaskRepository.findByCropIdAndActiveTrue(cropId)
                .stream()
                .map(this::map)
                .toList();
    }

    public void markCompleted(Long taskId) {

        CropTask task = cropTaskRepository.findByIdAndActiveTrue(taskId)
                .orElseThrow(() -> new ResourceNotFoundException("Task not found"));

        if (task.isCompleted()) {
            throw new IllegalStateException("Task already completed");
        }

        task.setCompleted(true);
        cropTaskRepository.save(task);
    }

    private CropTaskResponseDTO map(CropTask task) {

        CropTaskResponseDTO dto = new CropTaskResponseDTO();
        dto.setId(task.getId());
        dto.setTaskType(task.getTaskType());
        dto.setDueDate(task.getDueDate());
        dto.setCompleted(task.isCompleted());

        return dto;
    }
}