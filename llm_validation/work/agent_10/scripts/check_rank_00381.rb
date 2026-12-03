# Stdlib-only deterministic check for rank 381 (agent_10). No network, no writes.
Employee = Struct.new(:name, :age)
all = [Employee.new('Ann', 30), Employee.new('Jack', 34), Employee.new('Bob', 40)]
raise 'A' unless all.is_a?(Array) && Array.ancestors.include?(Enumerable)
jack = all.find { |e| e.name == 'Jack' }
raise 'B' unless jack.age == 34
raise 'C' unless all.find { |e| e.name == 'Zed' }.nil?          # nil, not []
raise 'D' unless all.detect { |e| e.name == 'Jack' } == jack      # alias
by_name = Hash[all.map { |e| [e.name, e] }]
raise 'E' unless by_name['Jack'] == jack
dups = [Employee.new('Jack', 1), Employee.new('Jack', 2)]
raise 'F' unless Hash[dups.map { |e| [e.name, e] }]['Jack'].age == 2  # last wins
raise 'G' unless all.select { |e| e.name == 'Jack' } == [jack]
# V4 false claim: Array#find does not take a hash of attribute criteria
r = all.find(:name => 'Jack')
raise 'H' if r == jack
puts "find(hash) returned #{r.class}"
raise 'I' unless r.is_a?(Enumerator)
puts "all checks passed"
