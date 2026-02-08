"""
simulation_controller.py
Acts as a bridge between UI and Simulation business logic
Handles thread-safety and signal/slot communication
"""

from PySide6.QtCore import QObject, Signal, Slot, QTimer
from typing import Optional, Dict, Any
import logging
from datetime import datetime
import threading

try:
    from src.simulation.simulation import get_simulation, SmartGridSimulation
    SIMULATION_AVAILABLE = True
except ImportError:
    SIMULATION_AVAILABLE = False


class SimulationController(QObject):
    """
    Controller that mediates between UI and Simulation
    Handles all thread-safety concerns
    """
    
    # Signals that UI can connect to (emitted from background threads)
    simulation_state_updated = Signal(dict)  # Real-time updates
    simulation_progress_updated = Signal(dict)  # Progress updates
    simulation_started = Signal()
    simulation_paused = Signal()
    simulation_resumed = Signal()
    simulation_stopped = Signal(dict)  # Pass final results
    simulation_error = Signal(str)  # Error messages
    
    # Signals for UI to emit (connected to slots)
    request_start_simulation = Signal(float)  # Speed parameter
    request_pause_simulation = Signal()
    request_resume_simulation = Signal()
    request_stop_simulation = Signal()
    request_update_time_range = Signal(dict)  # Time range dict
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger("SimulationController")
        
        # Business logic layer
        self.simulation: Optional[SmartGridSimulation] = None
        self._initialize_simulation()
        
        # State
        self.is_running = False
        self.is_paused = False
        
        # Connect signals to slots
        self._connect_signals()
        
        # Setup update timer for polling simulation state
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._poll_simulation_state)
        self.update_timer.setInterval(100)  # 100ms update rate
        
        self.logger.info("SimulationController initialized")
    
    def _initialize_simulation(self):
        """Initialize the business logic layer"""
        if SIMULATION_AVAILABLE:
            try:
                self.simulation = get_simulation()
                # Subscribe simulation to our callback (will be thread-safe)
                self.simulation.subscribe(self._on_simulation_update)
                self.logger.info("Connected to simulation system")
            except Exception as e:
                self.logger.error(f"Failed to initialize simulation: {e}")
                self.simulation = None
                self.simulation_error.emit(f"Simulation unavailable: {e}")
    
    def _connect_signals(self):
        """Connect UI signals to controller slots"""
        self.request_start_simulation.connect(self.start_simulation)
        self.request_pause_simulation.connect(self.pause_simulation)
        self.request_resume_simulation.connect(self.resume_simulation)
        self.request_stop_simulation.connect(self.stop_simulation)
        self.request_update_time_range.connect(self.update_time_range)
    
    @Slot(float)
    def start_simulation(self, speed: float = 60.0):
        """Start simulation - called from UI thread"""
        if not self.simulation:
            self.simulation_error.emit("Simulation not available")
            return
        
        if self.is_running:
            self.simulation_error.emit("Simulation is already running")
            return
        
        try:
            # Validate time range before starting
            time_manager = self.simulation.get_time_manager()
            is_valid, error_msg = time_manager.validate_for_simulation()
            if not is_valid:
                self.simulation_error.emit(f"Invalid time range: {error_msg}")
                return
            
            # Start in background thread
            self.is_running = True
            self.is_paused = False
            
            # Start update timer
            self.update_timer.start()
            
            # Emit signal to UI
            self.simulation_started.emit()
            
            # Start simulation in background
            import threading
            simulation_thread = threading.Thread(
                target=self._run_simulation_in_thread,
                args=(speed,),
                daemon=True,
                name="SimulationWorker"
            )
            simulation_thread.start()
            
            self.logger.info(f"Simulation started with speed={speed}x")
            
        except Exception as e:
            self.logger.error(f"Failed to start simulation: {e}")
            self.simulation_error.emit(f"Failed to start: {str(e)}")
            self.is_running = False
            self.update_timer.stop()
    
    def _run_simulation_in_thread(self, speed: float):
        """Run simulation in background thread"""
        try:
            # This runs in background thread
            success = self.simulation.start_simulation(speed=speed)
            if not success:
                self.simulation_error.emit("Failed to start simulation")
                self.is_running = False
                # Use QTimer.singleShot to stop timer in main thread
                QTimer.singleShot(0, self.update_timer.stop)
        except Exception as e:
            self.logger.error(f"Simulation thread error: {e}")
            self.simulation_error.emit(f"Simulation error: {str(e)}")
            self.is_running = False
            QTimer.singleShot(0, self.update_timer.stop)
    
    @Slot()
    def pause_simulation(self):
        """Pause simulation - called from UI thread"""
        if self.simulation and self.is_running and not self.is_paused:
            self.simulation.pause_simulation()
            self.is_paused = True
            self.update_timer.stop()  # Stop updates while paused
            self.simulation_paused.emit()
            self.logger.info("Simulation paused")
    
    @Slot()
    def resume_simulation(self):
        """Resume simulation - called from UI thread"""
        if self.simulation and self.is_running and self.is_paused:
            self.simulation.resume_simulation()
            self.is_paused = False
            self.update_timer.start()  # Resume updates
            self.simulation_resumed.emit()
            self.logger.info("Simulation resumed")
    
    @Slot()
    def stop_simulation(self):
        """Stop simulation - called from UI thread"""
        if self.simulation and self.is_running:
            self.simulation.stop_simulation()
            self.is_running = False
            self.is_paused = False
            self.update_timer.stop()
            
            # Get final results
            results = {}
            if self.simulation:
                try:
                    results = self.simulation.results.copy()
                except:
                    pass
            
            self.simulation_stopped.emit(results)
            self.logger.info("Simulation stopped")
    
    @Slot(dict)
    def update_time_range(self, time_data: dict):
        """Update time range - called from UI thread"""
        if not self.simulation:
            return
        
        try:
            # Update simulation's time range
            self.simulation.update_time_range_from_manager()
            
            # Get current state to update UI
            state = self.simulation.get_current_state()
            self.simulation_state_updated.emit(state)
            
        except Exception as e:
            self.logger.error(f"Failed to update time range: {e}")
            self.simulation_error.emit(f"Time range error: {str(e)}")
    
    def _on_simulation_update(self, state: dict):
        """
        Callback from simulation (may be called from any thread)
        We use a signal to ensure thread-safe delivery to UI
        """
        # Emit signal - Qt will handle thread safety
        self.simulation_state_updated.emit(state)
    
    def _poll_simulation_state(self):
        """
        Poll simulation state periodically
        This runs in the main thread (connected to QTimer)
        """
        if not self.simulation or not self.is_running:
            return
        
        try:
            # Check if simulation is still running
            if not self.simulation.state.is_running:
                self.is_running = False
                self.update_timer.stop()
                
                # Get final results
                results = {}
                try:
                    results = self.simulation.results.copy()
                except:
                    pass
                
                self.simulation_stopped.emit(results)
                return
            
            # Get progress info
            progress = self.simulation.get_progress()
            self.simulation_progress_updated.emit(progress)
            
        except Exception as e:
            self.logger.error(f"Error polling simulation: {e}")
    
    def get_current_state(self) -> Dict[str, Any]:
        """Get current simulation state (thread-safe)"""
        if self.simulation:
            return self.simulation.get_current_state()
        return {}
    
    def get_simulation_summary(self) -> Dict[str, Any]:
        """Get simulation summary (thread-safe)"""
        if self.simulation:
            return self.simulation.get_simulation_summary()
        return {}
    
    def get_history_dataframe(self):
        """Get history data (thread-safe)"""
        if self.simulation:
            return self.simulation.get_history_dataframe()
        return None
    
    def cleanup(self):
        """Cleanup resources"""
        if self.simulation and self.is_running:
            self.simulation.stop_simulation()
        self.update_timer.stop()


# Singleton instance
_controller_instance = None

def get_simulation_controller() -> SimulationController:
    """Get singleton instance of SimulationController"""
    global _controller_instance
    if _controller_instance is None:
        _controller_instance = SimulationController()
    return _controller_instance
