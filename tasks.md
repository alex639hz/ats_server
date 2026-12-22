user story:

station is up and running. 

user/client would like to:
1) open a dashboard,
2) locate specific station from station list (by name, project, test/spec, dut type etc.) and connect to it.
2.1) and allow to list station(s) as a group and allow groupe control panel (see below) 
3) view station details 
4) view current status (executing test and its progress)   
5) set a test suite to be executed
6) control test execution (start/stop/terminate current test, start/stop/terminate test suite)

7) build report 

8) users must be identified so a user can interact with a permitted stations only

--------------------
 *) when test is executed the system registers operator name using authenticated user 

admin would like to setup a station configurations:
1) station project, dut type and connected instruments

# solution

1) station should update a runtime table in db every X seconds
a client UI will fetch runtime collection and construct station list.

- list will show stations status - client check last ping time and compares to current time if delta too large assume disconnected (or connected if in time range)
each station can be "processing", "idle" or "disconnected"

- user can filter the station list based on parameters (project, dut type, test domain (usb/dp/...) )

- the list should allow quick operations for selected station or for the whole list
operations are: start, stop, terminate test suite 
- user can navigate into station page by clicking the item in a list 

3) station details:
- station location (what site/lab/floor/area)
  project details (board/dut type, phase etc.)
  (station.json)
- used instruments (instruments.json)
- defined test suite (run_test.json)
- current execution (processing/idle)
- station control panel (start/stop/terminate)

