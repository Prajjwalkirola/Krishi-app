package com.krishi.app.repository;

import com.krishi.app.model.CallSession;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.Optional;
import java.util.List;

@Repository
public interface CallSessionRepository extends JpaRepository<CallSession, Long> {
    Optional<CallSession> findByCallSid(String callSid);
    List<CallSession> findByPhoneNumber(String phoneNumber);
    List<CallSession> findByStatus(String status);
    List<CallSession> findByFarmerIdOrderByStartTimeDesc(Long farmerId);
}
