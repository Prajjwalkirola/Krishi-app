package com.krishi.app.service.scheduler;

import java.time.LocalDate;
import java.util.List;

import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import com.krishi.app.model.CropTask;
import com.krishi.app.repository.CropTaskRepository;

@Component
public class TaskReminderScheduler {

    private final CropTaskRepository cropTaskRepository;

    public TaskReminderScheduler(CropTaskRepository cropTaskRepository) {
        this.cropTaskRepository = cropTaskRepository;
    }

    @Scheduled(cron = "0 0 8 * * *") // daily 8 AM
    public void runDailyReminders() {

        List<CropTask> dueTasks = cropTaskRepository.findByActiveTrueAndCompletedFalseAndDueDateLessThanEqual(
                LocalDate.now());

        for (CropTask task : dueTasks) {
            // 🔔 later -> notification service
            System.out.println("Reminder for task: " + task.getTaskType());
        }
    }
}