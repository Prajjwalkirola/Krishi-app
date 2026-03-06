package com.krishi.app.service.task;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.krishi.app.model.Crop;
import com.krishi.app.model.Task;
import com.krishi.app.repository.TaskRepository;

@Service
@Transactional
public class AutoTaskGeneratorService {

    private final TaskRepository taskRepository;

    public AutoTaskGeneratorService(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }

    public void generateTasksForCrop(Crop crop) {

        List<Task> tasks = new ArrayList<>();

        LocalDate base = crop.getPlantingDate() != null ? crop.getPlantingDate().toLocalDate()
                : crop.getCreatedAt().toLocalDate();

        tasks.add(build(crop, "IRRIGATION", base.plusDays(3)));
        tasks.add(build(crop, "FERTILIZER", base.plusDays(10)));
        tasks.add(build(crop, "PEST_CHECK", base.plusDays(15)));
        tasks.add(build(crop, "HARVEST", base.plusDays(90)));

        taskRepository.saveAll(tasks);
    }

    private Task build(Crop crop, String type, LocalDate dueDate) {

        Task task = new Task();
        task.setTitle(type);
        task.setCategory(type);
        task.setDueDate(dueDate);
        task.setStatus("Pending");
        // TODO: Fix - crop.getUser() no longer exists, use crop.getFarmer() if needed
        // task.setUser(crop.getUser());
        task.setCrop(crop);

        return task;
    }
}