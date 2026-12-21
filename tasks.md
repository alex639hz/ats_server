# define validation cycle operation:

Each station should have a specific procedure which executes validation tests. 
Such a procedure will have a uniqe name "validator".
Validator will be an empty procedure.

Using validator procedurte the system can control and monitor:

- station mode. "processing" means validator is executing.  "idle" means validator is not executing.
if validator is executing = means processsing mode
if validator is not executing = means processsing idle

- control what test should be executed.
at atart validator procedure should load a test procedure into itself. 
this means that validator should recieve parameters such as test name/path from which to load the test.
then validaotr loads the steps into itself and start the execution of these steps.

for example: