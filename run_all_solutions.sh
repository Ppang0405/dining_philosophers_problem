#!/bin/bash

################################################################################
# Dining Philosophers Problem - Solution Runner Script
#
# This script runs all three Dining Philosophers solutions sequentially.
# This allows for easy comparison of the different approaches.
#
# Usage:
#   ./run_all_solutions.sh
#
# Requirements:
#   - Python 3.7+ installed
#   - Solution files in the same directory
################################################################################

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Configuration
TIMEOUT=30  # Timeout in seconds for each solution

# Python command detection
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo -e "${RED}Error: Python is not installed or not in PATH${NC}"
    exit 1
fi

# Verify Python version (requires 3.7+)
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
MAJOR_VERSION=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR_VERSION=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$MAJOR_VERSION" -lt 3 ] || ([ "$MAJOR_VERSION" -eq 3 ] && [ "$MINOR_VERSION" -lt 7 ]); then
    echo -e "${RED}Error: Python 3.7 or higher is required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi

################################################################################
# Function: run_solution
# Description: Run a single solution script and display its output
# Arguments:
#   $1 - Script name
#   $2 - Solution name (human-readable)
################################################################################
run_solution() {
    local script_name="$1"
    local solution_name="$2"
    
    echo ""
    echo -e "${MAGENTA}${BOLD}======================================================================${NC}"
    echo -e "${CYAN}${BOLD}Running: $solution_name${NC}"
    echo -e "${MAGENTA}${BOLD}======================================================================${NC}"
    echo ""
    
    # Check if script exists
    if [ ! -f "$script_name" ]; then
        echo -e "${RED}⚠ Error: Could not find $script_name${NC}"
        return 1
    fi
    
    # Run the script with timeout (compatible with both Linux and macOS)
    if command -v timeout &> /dev/null; then
        # GNU timeout (Linux)
        if timeout $TIMEOUT $PYTHON_CMD "$script_name" 2>&1; then
            echo -e "${GREEN}✓ Solution completed successfully${NC}"
            return 0
        else
            local exit_code=$?
            if [ $exit_code -eq 124 ]; then
                echo -e "${YELLOW}⚠ Solution timed out after ${TIMEOUT} seconds${NC}"
            else
                echo -e "${RED}⚠ Script exited with code $exit_code${NC}"
            fi
            return $exit_code
        fi
    elif command -v gtimeout &> /dev/null; then
        # GNU timeout via coreutils on macOS (brew install coreutils)
        if gtimeout $TIMEOUT $PYTHON_CMD "$script_name" 2>&1; then
            echo -e "${GREEN}✓ Solution completed successfully${NC}"
            return 0
        else
            local exit_code=$?
            if [ $exit_code -eq 124 ]; then
                echo -e "${YELLOW}⚠ Solution timed out after ${TIMEOUT} seconds${NC}"
            else
                echo -e "${RED}⚠ Script exited with code $exit_code${NC}"
            fi
            return $exit_code
        fi
    else
        # Fallback: no timeout (works on all systems)
        if $PYTHON_CMD "$script_name" 2>&1; then
            echo -e "${GREEN}✓ Solution completed successfully${NC}"
            return 0
        else
            local exit_code=$?
            echo -e "${RED}⚠ Script exited with code $exit_code${NC}"
            return $exit_code
        fi
    fi
}

################################################################################
# Function: print_header
# Description: Print the script header with information
################################################################################
print_header() {
    echo -e "${BLUE}${BOLD}======================================================================${NC}"
    echo -e "${BLUE}${BOLD}       DINING PHILOSOPHERS PROBLEM - SOLUTION COMPARISON${NC}"
    echo -e "${BLUE}${BOLD}======================================================================${NC}"
    echo ""
    echo -e "This script will run all three solutions sequentially:"
    echo -e "  ${GREEN}1.${NC} Mutex/Arbitrator Solution"
    echo -e "  ${GREEN}2.${NC} Resource Hierarchy Solution"
    echo -e "  ${GREEN}3.${NC} Actor Model Solution"
    echo ""
    echo -e "Python version: ${CYAN}$PYTHON_VERSION${NC}"
    echo -e "Timeout per solution: ${CYAN}${TIMEOUT}s${NC}"
    echo ""
    echo -e "${YELLOW}Press Ctrl+C to stop at any time.${NC}"
    echo ""
    
    # Brief pause to let user read
    sleep 2
}

################################################################################
# Function: print_summary
# Description: Print summary of results
# Arguments:
#   $1 - Exit code from mutex solution
#   $2 - Exit code from resource hierarchy solution
#   $3 - Exit code from actor solution
################################################################################
print_summary() {
    local mutex_result=$1
    local hierarchy_result=$2
    local actor_result=$3
    
    echo ""
    echo -e "${BLUE}${BOLD}======================================================================${NC}"
    echo -e "${BLUE}${BOLD}                      SUMMARY OF RESULTS${NC}"
    echo -e "${BLUE}${BOLD}======================================================================${NC}"
    echo ""
    
    # Print individual results
    print_result_line "Mutex/Arbitrator Solution" $mutex_result
    print_result_line "Resource Hierarchy Solution" $hierarchy_result
    print_result_line "Actor Model Solution" $actor_result
    
    echo ""
    echo -e "${BOLD}Key Observations:${NC}"
    echo -e "  • ${CYAN}Mutex:${NC} Uses centralized waiter, limiting N-1 philosophers"
    echo -e "  • ${CYAN}Resource Hierarchy:${NC} Picks lower-numbered fork first"
    echo -e "  • ${CYAN}Actor Model:${NC} Asynchronous message passing, no shared state"
    echo ""
    
    # Overall result
    if [ $mutex_result -eq 0 ] && [ $hierarchy_result -eq 0 ] && [ $actor_result -eq 0 ]; then
        echo -e "${GREEN}${BOLD}✓ All solutions completed successfully!${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠ Some solutions encountered issues. See details above.${NC}"
        return 1
    fi
}

################################################################################
# Function: print_result_line
# Description: Print a single result line with colored status
# Arguments:
#   $1 - Solution name
#   $2 - Exit code
################################################################################
print_result_line() {
    local name="$1"
    local code=$2
    
    if [ $code -eq 0 ]; then
        echo -e "  ${GREEN}✓${NC} $name: ${GREEN}Success${NC}"
    elif [ $code -eq 124 ]; then
        echo -e "  ${YELLOW}⚠${NC} $name: ${YELLOW}Timeout${NC}"
    else
        echo -e "  ${RED}✗${NC} $name: ${RED}Failed (exit code: $code)${NC}"
    fi
}

################################################################################
# Function: cleanup
# Description: Cleanup function called on script exit
################################################################################
cleanup() {
    echo ""
    echo -e "${YELLOW}${BOLD}⚠ Script interrupted by user${NC}"
    exit 130
}

# Trap Ctrl+C (SIGINT)
trap cleanup SIGINT

################################################################################
# Main execution
################################################################################

# Print header
print_header

# Define solutions
declare -a SOLUTIONS=(
    "mutex_solution.py:Mutex/Arbitrator Solution"
    "resource_hierarchy_solution.py:Resource Hierarchy Solution"
    "actor_solution.py:Actor Model Solution"
)

# Track results
MUTEX_RESULT=0
HIERARCHY_RESULT=0
ACTOR_RESULT=0

# Run each solution
for solution in "${SOLUTIONS[@]}"; do
    IFS=':' read -r script_name solution_name <<< "$solution"
    
    run_solution "$script_name" "$solution_name"
    result=$?
    
    # Store result based on which solution it was
    if [[ "$script_name" == "mutex_solution.py" ]]; then
        MUTEX_RESULT=$result
    elif [[ "$script_name" == "resource_hierarchy_solution.py" ]]; then
        HIERARCHY_RESULT=$result
    elif [[ "$script_name" == "actor_solution.py" ]]; then
        ACTOR_RESULT=$result
    fi
    
    # Brief pause between solutions
    sleep 1
done

# Print summary
print_summary $MUTEX_RESULT $HIERARCHY_RESULT $ACTOR_RESULT
final_result=$?

echo ""
echo -e "${BLUE}${BOLD}======================================================================${NC}"
echo -e "${BLUE}${BOLD}                    EXECUTION COMPLETED${NC}"
echo -e "${BLUE}${BOLD}======================================================================${NC}"
echo ""

exit $final_result

